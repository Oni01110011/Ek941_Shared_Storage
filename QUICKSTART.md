# MinIO Projekt - Schnellstart

## ✅ Was ist fertig?

- ✅ Kubernetes Cluster (Minikube)
- ✅ MinIO Server mit 2 Buckets
- ✅ Prometheus Monitoring
- ✅ Grafana mit Live-Dashboard
- ✅ Benchmark Tool
- ✅ Image-Processing Workflow

## 🚀 Services starten

### 1. Minikube starten (falls nicht läuft)

```bash
minikube start
```

### 2. Port-Forwards starten

```bash
cd /Users/b/Schule/SYT/EK941
./scripts/start_portforwards.sh
```

**Halte dieses Terminal offen!**

## 🌐 Zugriff

| Service | URL | Login |
|---------|-----|-------|
| **MinIO Console** | http://localhost:19001 | minioadmin / minioadmin123 |
| **Grafana Dashboard** | http://localhost:13000/d/minio-live | admin / admin123 |
| Prometheus | http://localhost:19090 | - |

## 📊 Grafana Dashboard mit Daten füllen

```bash
# Benchmark starten (erzeugt Last)
kubectl delete job minio-benchmark -n minio
kubectl apply -f k8s/app/jobs.yaml

# Dann in Grafana beobachten:
# - Network Traffic zeigt Upload/Download Spikes
# - API Requests zeigt Operationen/sec
```

## 🎯 Wichtige Befehle

```bash
# Status prüfen
kubectl get pods -A

# Logs ansehen
kubectl logs -n minio -l app=minio
kubectl logs -n minio job/minio-benchmark

# Benchmark-Ergebnisse
kubectl logs -n minio job/minio-benchmark | grep -A 20 "Sequential"

# Services neu starten
kubectl rollout restart deployment/minio -n minio
kubectl rollout restart deployment/grafana -n monitoring

# Alles stoppen
minikube stop

# Alles löschen
minikube delete
```

## 📁 Wichtige Dateien

- **README.md** - Hauptdokumentation
- **docs/INSTALLATION.md** - Vollständige Installationsanleitung
- **docs/BENCHMARKS.md** - Benchmark-Methodiken
- **docs/GRAFANA.md** - Grafana Dashboard Anleitung
- **ZUGRIFF.md** - Diese Datei

## 🎓 Für die Abgabe

### Screenshots machen:

1. **MinIO Console** (http://localhost:19001)
   - Bucket-Übersicht zeigen

2. **Grafana Dashboard** (http://localhost:13000/d/minio-live)
   - Während Benchmark läuft
   - Zeigt Network Traffic & API Requests

3. **Benchmark-Ergebnisse**
   ```bash
   kubectl logs -n minio job/minio-benchmark > benchmark-results.txt
   ```

### Deliverables:

- ✅ Code (GitHub)
- ✅ README.md mit Architektur & Ergebnissen
- ✅ Benchmark-Dokumentation
- ✅ Screenshots von Grafana
- ✅ Kubernetes YAML Files

## 🔧 Troubleshooting

**"Connection refused" im Browser**
```bash
# Prüfe ob Port-Forwards laufen
ps aux | grep "port-forward"

# Neu starten
./scripts/start_portforwards.sh
```

**"No data" in Grafana**
```bash
# Benchmark starten um Traffic zu erzeugen
kubectl delete job minio-benchmark -n minio
kubectl apply -f k8s/app/jobs.yaml
```

**MinIO Pod startet nicht**
```bash
kubectl describe pod -n minio -l app=minio
kubectl logs -n minio -l app=minio
```
