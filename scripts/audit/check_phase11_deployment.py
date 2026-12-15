"""Essais Docker/Kubernetes locaux ; aucun contexte implicite ni publication."""
import argparse
from datetime import UTC, datetime
import io
import json
import os
import subprocess
import tarfile
import time

import yaml

from scripts.dashboard.catalog import ROOT
from scripts.operations.bundle import build_bundle, encoded, verify_bundle

PROFILE = 'energy-phase11-20261215'
KUBECONFIG = ROOT / 'reports/runtime/phase11-kubeconfig'


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Recipe:
    def __init__(self):
        self.target = ROOT / 'reports/phase11/deployment' / datetime.now(UTC).strftime('%Y%m%dT%H%M%S%fZ')
        self.target.mkdir(parents=True, exist_ok=False)
        self.sequence = 0

    def command(self, arguments, *, data=None, check=True, timeout=180):
        self.sequence += 1
        result = subprocess.run(arguments, input=data, capture_output=True, timeout=timeout)
        (self.target / f'command-{self.sequence:03d}.log').write_bytes(result.stdout + result.stderr)
        if check and result.returncode:
            raise ValueError(f'Commande de recette refusée : journal {self.sequence}, code {result.returncode}')
        return result

    def save(self, value):
        (self.target / 'report.json').write_bytes(encoded(value))


HTTP_CHECK = """
import json, urllib.request
def call(path, body=None):
 data=None if body is None else json.dumps(body).encode()
 r=urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8011'+path,data=data,headers={'Content-Type':'application/json'}), timeout=10)
 return json.load(r)
assert call('/livez')['status']=='alive'
assert call('/readyz')['status']=='ready'
assert len(call('/v1/catalog')['result']['datasets'])==20
assert call('/v1/query',{'dataset':'demand','limit':2})['result']['total_records']>2
answer=call('/v1/copilot/ask',{'question':'Couverture GO decalage saisonnier 2027'})
assert answer['status']=='answered'
assert float(answer['tool']['result']['annual'][0]['coverage_pct'])==76
print(json.dumps({'http':'passed','tables':20,'copilot_go_coverage_pct':76}))
"""


def docker_check(recipe):
    bundle, identity = build_bundle(ROOT, recipe.target / 'bundles')
    name = 'energy-phase11-' + recipe.target.name.lower()
    volume = name + '-state'
    recipe.command(['docker', 'volume', 'create', volume])
    recipe.command(['docker', 'run', '--rm', '--network=none', '--user=0:0', '--entrypoint=chown',
                    '--mount', f'type=volume,src={volume},dst=/state', 'energy-phase11:local', '10001:10001', '/state'])
    recipe.command(['docker', 'run', '-d', '--name', name, '--network=none', '--read-only', '--cap-drop=ALL',
                    '--group-add', str(os.getgid()),
                    '--security-opt=no-new-privileges', '--memory=1536m', '--cpus=2', '--pids-limit=128',
                    '--tmpfs', '/tmp:rw,noexec,nosuid,size=64m,uid=10001,gid=10001',
                    '--mount', f'type=bind,src={bundle},dst=/bundle,readonly',
                    '--mount', f'type=volume,src={volume},dst=/state',
                    '-e', f'ENERGY_BUNDLE_ID={identity}', 'energy-phase11:local'])
    try:
        alive = False
        for _ in range(40):
            result = recipe.command(['docker', 'exec', name, 'python', '-c', HTTP_CHECK], check=False)
            if result.returncode == 0:
                alive = True
                break
            time.sleep(1)
        require(alive, 'HTTP Docker indisponible')
        permissions = """
from pathlib import Path
import os
assert os.getuid()==10001
for name in ['/bundle/write-refused','/opt/energy/write-refused']:
 try: Path(name).write_text('test')
 except OSError: pass
 else: raise ValueError('write accepted')
assert not Path('/opt/energy/.env').exists()
assert not Path('/opt/energy/data').exists()
assert not Path('/opt/energy/reports').exists()
print('read_only_non_root_ok')
"""
        recipe.command(['docker', 'exec', name, 'python', '-c', permissions])
        # Le volume de journal doit survivre à un redémarrage du conteneur.
        recipe.command(['docker', 'restart', name])
        for _ in range(40):
            result = recipe.command(['docker', 'exec', name, 'python', '-c', HTTP_CHECK], check=False)
            if result.returncode == 0:
                break
            time.sleep(1)
        require(result.returncode == 0, 'Redémarrage Docker échoué')
        inspection = json.loads(recipe.command(['docker', 'inspect', name]).stdout)[0]
        image = json.loads(recipe.command(['docker', 'image', 'inspect', 'energy-phase11:local']).stdout)[0]
        recipe.command(['docker', 'cp', f'{name}:/state', str(recipe.target / 'state')])
        recipe.save(dict(status='passed', bundle_id=identity, image_id=image['Id'], user=inspection['Config']['User'],
                         read_only_root=inspection['HostConfig']['ReadonlyRootfs'], network='none',
                         restart_verified=True, http=True, state_volume=volume, external_llm=False))
    finally:
        recipe.command(['docker', 'logs', name], check=False)
        recipe.command(['docker', 'stop', name], check=False)
    verify_bundle(bundle, identity)


def kubernetes_check(recipe):
    # Refus d'utiliser un contexte existant par défaut.
    require(KUBECONFIG.is_file(), 'Kubeconfig dédié absent')
    prefix = ['kubectl', f'--kubeconfig={KUBECONFIG}', f'--context={PROFILE}']

    def kube(*arguments, **kwargs):
        return recipe.command(prefix + list(arguments), **kwargs)

    bundle, identity = build_bundle(ROOT, recipe.target / 'bundles')
    environment = dict(os.environ, MINIKUBE_HOME=str(ROOT / 'reports/runtime/minikube-phase11'), KUBECONFIG=str(KUBECONFIG))
    result = subprocess.run(['minikube', '-p', PROFILE, 'image', 'load', 'energy-phase11:local'],
                            capture_output=True, timeout=240, env=environment)
    (recipe.target / 'image-load.log').write_bytes(result.stdout + result.stderr)
    require(result.returncode == 0, 'Chargement image Kubernetes refusé')
    documents = list(yaml.safe_load_all((ROOT / 'deployment/kubernetes.yaml').read_text()))
    for item in documents:
        if item['kind'] == 'Deployment':
            item['spec']['replicas'] = 0
            item['spec']['template']['spec']['containers'][0]['env'][0]['value'] = identity
    raw = yaml.safe_dump_all(documents).encode()
    (recipe.target / 'rendered.yaml').write_bytes(raw)
    kube('apply', '-f', '-', data=raw)
    kube('apply', '--dry-run=server', '-f', '-', data=raw)
    security = dict(runAsNonRoot=True, runAsUser=10001, runAsGroup=10001, fsGroup=10001,
                    seccompProfile=dict(type='RuntimeDefault'))
    container_security = dict(allowPrivilegeEscalation=False, readOnlyRootFilesystem=True, capabilities=dict(drop=['ALL']))

    def pod(name, role):
        return dict(apiVersion='v1', kind='Pod', metadata=dict(name=name, namespace='energy-phase11', labels=dict(role=role)),
                    spec=dict(automountServiceAccountToken=False, securityContext=security, restartPolicy='Never',
                              containers=[dict(name='client', image='energy-phase11:local', imagePullPolicy='Never',
                                  command=['python', '-c', 'import time; time.sleep(1800)'], securityContext=container_security,
                                  resources=dict(requests=dict(cpu='10m', memory='32Mi'), limits=dict(cpu='100m', memory='128Mi')))]))

    seed = pod('bundle-seed', 'seed')
    seed['spec']['volumes'] = [dict(name='bundle', persistentVolumeClaim=dict(claimName='energy-bundle'))]
    seed['spec']['containers'][0]['volumeMounts'] = [dict(name='bundle', mountPath='/bundle')]
    kube('apply', '-f', '-', data=encoded(seed))
    kube('-n', 'energy-phase11', 'wait', '--for=condition=Ready', 'pod/bundle-seed', '--timeout=120s')
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode='w') as archive:
        for file in sorted(bundle.rglob('*')):
            if file.is_file():
                archive.add(file, arcname=file.relative_to(bundle).as_posix(), recursive=False)
    kube('-n', 'energy-phase11', 'exec', '-i', 'bundle-seed', '--', 'tar', '--no-same-owner', '-xf', '-', '-C', '/bundle',
         data=stream.getvalue())
    kube('-n', 'energy-phase11', 'scale', 'deployment/energy-api', '--replicas=1')
    kube('-n', 'energy-phase11', 'rollout', 'status', 'deployment/energy-api', '--timeout=180s')
    kube('-n', 'energy-phase11', 'exec', 'deployment/energy-api', '--', 'python', '-c', HTTP_CHECK)
    journal_count = "from pathlib import Path; print(sum(len(p.read_text().splitlines()) for p in Path('/state/business').glob('*.jsonl')))"
    before = int(kube('-n', 'energy-phase11', 'exec', 'deployment/energy-api', '--', 'python', '-c', journal_count).stdout)
    kube('-n', 'energy-phase11', 'rollout', 'restart', 'deployment/energy-api')
    kube('-n', 'energy-phase11', 'rollout', 'status', 'deployment/energy-api', '--timeout=180s')
    after = int(kube('-n', 'energy-phase11', 'exec', 'deployment/energy-api', '--', 'python', '-c', journal_count).stdout)
    require(after >= before > 0, 'Journal perdu après redémarrage Kubernetes')
    kube('-n', 'energy-phase11', 'exec', 'deployment/energy-api', '--', 'python', '-c', HTTP_CHECK)
    for name, role in [('allowed-client', 'energy-client'), ('denied-client', 'other')]:
        kube('apply', '-f', '-', data=encoded(pod(name, role)))
        kube('-n', 'energy-phase11', 'wait', '--for=condition=Ready', f'pod/{name}', '--timeout=90s')
    service = json.loads(kube('-n', 'energy-phase11', 'get', 'service/energy-api', '-o', 'json').stdout)
    ip = service['spec']['clusterIP']
    allowed = f"import urllib.request; r=urllib.request.urlopen(urllib.request.Request('http://{ip}:8011/readyz', headers={{'Host':'energy-api:8011'}}), timeout=5); assert r.status==200; print('allowed_client_ok')"
    kube('-n', 'energy-phase11', 'exec', 'allowed-client', '--', 'python', '-c', allowed)
    denied = f"import socket; s=socket.socket(); s.settimeout(3); result=s.connect_ex(('{ip}',8011)); assert result!=0; print('network_denial_ok')"
    kube('-n', 'energy-phase11', 'exec', 'denied-client', '--', 'python', '-c', denied)
    egress = "import socket; s=socket.socket(); s.settimeout(3); result=s.connect_ex(('1.1.1.1',443)); assert result!=0; print('egress_denial_ok')"
    kube('-n', 'energy-phase11', 'exec', 'deployment/energy-api', '--', 'python', '-c', egress)
    privileged = pod('privileged-refused', 'other')
    privileged['spec']['containers'][0]['securityContext']['privileged'] = True
    privileged['spec']['containers'][0]['securityContext']['allowPrivilegeEscalation'] = True
    refusal = kube('apply', '--dry-run=server', '-f', '-', data=encoded(privileged), check=False)
    require(refusal.returncode != 0 and b'PodSecurity' in refusal.stderr, 'Pod privilégié accepté')
    archive = kube('-n', 'energy-phase11', 'exec', 'deployment/energy-api', '--', 'tar', '-cf', '-', '-C', '/state', '.')
    (recipe.target / 'state-backup.tar').write_bytes(archive.stdout)
    runtime = json.loads(kube('-n', 'energy-phase11', 'get', 'pods', '-l', 'app=energy-api', '-o', 'json').stdout)
    recipe.save(dict(status='passed', profile=PROFILE, bundle_id=identity, pod=runtime['items'][0]['metadata']['name'],
                     internal_service=True, allowed_client=True, denied_client=True, egress_denied=True,
                     privileged_admission_refused=True, state_persisted_after_restart=True, remote_deployment=False))
    verify_bundle(bundle, identity)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', choices=['docker', 'kubernetes'])
    args = parser.parse_args()
    recipe = Recipe()
    (docker_check if args.target == 'docker' else kubernetes_check)(recipe)
    print(recipe.target.relative_to(ROOT))
