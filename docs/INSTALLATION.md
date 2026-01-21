# Installation Guide

## Voraussetzungen

### macOS

```bash
# Docker Desktop installieren
# https://www.docker.com/products/docker-desktop

# Minikube installieren
brew install minikube

# kubectl installieren
brew install kubectl

# Helm installieren (optional)
brew install helm
```

### Linux (Ubuntu/Debian)

```bash
# Docker installieren
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# Minikube installieren
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube

# kubectl installieren
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install kubectl /usr/local/bin/kubectl
```

## Schritt-für-Schritt Installation

### 1. Repository klonen

```bash
git clone <repository-url>
cd EK941
```

### 2. Minikube starten

```bash
# Cluster starten
minikube start --cpus=4 --memory=4096 --driver=docker

# Status prüfen
minikube status
kubectl get nodes
```

### 3. MinIO deployen

```bash
# MinIO Namespace und Deployment erstellen
kubectl apply -f k8s/minio/minio-standalone.yaml

# Warten bis MinIO läuft
kubectl wait --for=condition=available --timeout=120s deployment/minio -n minio

# Status prüfen
kubectl get pods -n minio
```

### 4. Buckets erstellen

Die Buckets werden automatisch durch den Setup-Job erstellt:

```bash
# Job ausführen (falls nicht automatisch)
kubectl apply -f - <<EOF
apiVersion: batch/v1
kind: Job
metadata:
  name: minio-setup
  namespace: minio
spec:
  template:
    spec:
      containers:
        - name: mc
          image: minio/mc:latest
          command: ["/bin/sh", "-c"]
          args:
            - |
              mc alias set myminio http://minio.minio.svc.cluster.local:9000 minioadmin minioadmin123
              mc mb myminio/raw-images --ignore-existing
              mc mb myminio/processed-images --ignore-existing
      restartPolicy: Never
EOF

# Prüfen
kubectl logs -n minio job/minio-setup
```

### 5. Monitoring deployen

```bash
# Prometheus
kubectl apply -f k8s/monitoring/prometheus.yaml

# Grafana mit Dashboard
kubectl apply -f k8s/monitoring/grafana.yaml

# Warten
kubectl wait --for=condition=available --timeout=120s deployment/prometheus deployment/grafana -n monitoring
```

### 6. Application-Image bauen

```bash
# Docker-Environment auf Minikube setzen
eval $(minikube docker-env)

# Image bauen
cd src
docker build -t minio-image-processor:latest .
cd ..
```

### 7. Benchmark ausführen

```bash
# Jobs deployen
kubectl apply -f k8s/app/jobs.yaml

# Auf Completion warten
kubectl wait --for=condition=complete --timeout=180s job/minio-benchmark -n minio

# Ergebnisse anzeigen
kubectl logs -n minio job/minio-benchmark
```

## Zugriff auf Web-UIs

### Minikube IP ermitteln

```bash
minikube ip
# Beispiel: 192.168.49.2
```

### Services

| Service | Port | URL |
|---------|------|-----|
| MinIO Console | 30901 | http://<minikube-ip>:30901 |
| MinIO API | 30900 | http://<minikube-ip>:30900 |
| Grafana | 30300 | http://<minikube-ip>:30300 |
| Prometheus | 30090 | http://<minikube-ip>:30090 |

### Alternative: Port-Forward

```bash
# MinIO Console
kubectl port-forward -n minio svc/minio 9001:9001 &

# Grafana
kubectl port-forward -n monitoring svc/grafana 3000:3000 &

# Prometheus
kubectl port-forward -n monitoring svc/prometheus 9090:9090 &
```

Dann zugreifbar unter localhost:PORT.

## Fehlerbehebung

### Pod startet nicht

```bash
# Events prüfen
kubectl describe pod -n minio -l app=minio

# Logs prüfen
kubectl logs -n minio -l app=minio
```

### PVC Pending

```bash
# StorageClass prüfen
kubectl get sc
kubectl get pvc -n minio

# Falls nötig, Standard-StorageClass setzen
kubectl patch storageclass standard -p '{"metadata": {"annotations":{"storageclass.kubernetes.io/is-default-class":"true"}}}'
```

### Image Pull Fehler

```bash
# Sicherstellen, dass Docker-Env gesetzt ist
eval $(minikube docker-env)

# Image neu bauen
docker build -t minio-image-processor:latest src/
```

### Minikube Ressourcen-Probleme

```bash
# Cluster löschen und mit mehr Ressourcen neu starten
minikube delete
minikube start --cpus=4 --memory=8192 --driver=docker
```

## Aufräumen

```bash
# Alles löschen
kubectl delete -f k8s/app/jobs.yaml
kubectl delete -f k8s/monitoring/grafana.yaml
kubectl delete -f k8s/monitoring/prometheus.yaml
kubectl delete -f k8s/minio/minio-standalone.yaml

# Oder Cluster komplett stoppen
minikube stop

# Cluster löschen
minikube delete
```
