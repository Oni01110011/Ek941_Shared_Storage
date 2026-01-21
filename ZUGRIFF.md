# Zugriff auf die Services

## Problem: Browser kann nicht auf localhost zugreifen

Die Port-Forwards von diesem CLI-Tool sind nicht für deinen Browser sichtbar.

## ✅ Lösung: Script im eigenen Terminal ausführen

### Option 1: Script nutzen (Empfohlen)

```bash
cd /Users/b/Schule/SYT/EK941
./scripts/start_portforwards.sh
```

Das Script startet Port-Forwards und zeigt die URLs an. **Halte dieses Terminal offen!**

### Option 2: Manuell

Öffne ein **neues Terminal** und führe aus:

```bash
# MinIO
kubectl port-forward -n minio svc/minio 19001:9001 &

# Grafana
kubectl port-forward -n monitoring svc/grafana 13000:3000 &

# Prometheus
kubectl port-forward -n monitoring svc/prometheus 19090:9090 &
```

## URLs

Nach dem Start sind die Services erreichbar unter:

| Service | URL | Credentials |
|---------|-----|-------------|
| MinIO Console | http://localhost:19001 | minioadmin / minioadmin123 |
| Grafana | http://localhost:13000 | admin / admin123 |
| **Grafana Dashboard** | **http://localhost:13000/d/minio-live** | admin / admin123 |
| Prometheus | http://localhost:19090 | - |

## Alternative: minikube service

Falls Port-Forwards nicht funktionieren:

```bash
# MinIO (öffnet Browser automatisch)
minikube service minio-external -n minio

# Grafana
minikube service grafana -n monitoring
```

## Troubleshooting

### "Connection refused" im Browser

1. Ist das Port-Forward-Script noch am Laufen?
2. Teste mit curl: `curl http://localhost:19001`
3. Prüfe ob kubectl läuft: `ps aux | grep kubectl`

### Andere Ports verwenden

Falls Port bereits belegt:

```bash
kubectl port-forward -n minio svc/minio 29001:9001 &
kubectl port-forward -n monitoring svc/grafana 23000:3000 &
```

Dann: http://localhost:29001 und http://localhost:23000

### Prozesse beenden

```bash
# Alle kubectl port-forwards stoppen
killall kubectl

# Oder per PID
ps aux | grep "port-forward"
kill <PID>
```
