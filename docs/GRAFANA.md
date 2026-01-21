# Grafana Dashboard Anleitung

## ✅ Grafana ist erreichbar

URL: http://localhost:13000
User: `admin`
Pass: `admin123`

## 📊 Dashboard finden

### Schritt 1: Einloggen
1. Öffne http://localhost:13000
2. Login: admin / admin123
3. Bei "Change Password" kannst du auf "Skip" klicken

### Schritt 2: Dashboard öffnen

**Option A: Über Suche**
1. Klicke links auf das Lupen-Symbol 🔍 (Search)
2. Suche nach "MinIO Performance"
3. Klicke auf das Dashboard

**Option B: Über Dashboards-Menü**
1. Klicke links auf "Dashboards" (4 Quadrate)
2. Du solltest "MinIO Performance Dashboard" sehen
3. Klicke drauf

**Option C: Direkt-URL**
```
http://localhost:13000/d/minio-perf/minio-performance-dashboard
```

## 📈 Was das Dashboard zeigt

Das Dashboard enthält folgende Panels:

1. **MinIO Total Capacity** - Gesamtspeicher
2. **MinIO Free Space** - Freier Speicher
3. **MinIO Network I/O** - Upload/Download Traffic
4. **MinIO API Requests Rate** - Requests pro Sekunde
5. **MinIO Errors** - Fehlerhafte Requests
6. **Object Size Distribution** - Größenverteilung

## 🔥 Last generieren (um Daten zu sehen)

Die Grafiken zeigen nur Daten, wenn MinIO benutzt wird. Führe aus:

```bash
cd /Users/b/Schule/SYT/EK941
./scripts/generate_load.sh
```

Oder führe erneut den Benchmark aus:

```bash
# Neuen Benchmark starten
kubectl delete job minio-benchmark -n minio 2>/dev/null
kubectl create -f k8s/app/jobs.yaml

# Während der Benchmark läuft, zeigt Grafana Live-Daten!
```

## 🔧 Falls Dashboard fehlt

Wenn das Dashboard nicht erscheint:

```bash
# Grafana neu starten
kubectl rollout restart deployment/grafana -n monitoring

# Warten bis bereit
kubectl wait --for=condition=available --timeout=60s deployment/grafana -n monitoring

# Port-Forward neu starten (falls nötig)
```

## 📊 Metriken erklärt

### Network I/O Graph
- **Received (Upload)**: Daten die zu MinIO hochgeladen werden
- **Sent (Download)**: Daten die von MinIO heruntergeladen werden
- Zeigt MB/s während der Operationen

### API Requests Rate
- GET, PUT, DELETE Operationen
- Requests pro Sekunde
- Sichtbar während Benchmark oder Uploads

### Capacity
- Total Capacity: Gesamtgröße des PVCs (10Gi)
- Free Space: Noch verfügbarer Speicher

## 🎨 Dashboard anpassen

- Klicke oben rechts auf ⚙️ (Settings) um Dashboard zu bearbeiten
- Zeitbereich ändern: Oben rechts Clock-Symbol
- Auto-Refresh: Dropdown oben rechts (5s, 10s, 30s)

## 📸 Screenshots für Dokumentation

1. Starte Last-Generator oder Benchmark
2. Öffne Grafana Dashboard
3. Warte 1-2 Minuten für Daten
4. Screenshot machen:
   - Network I/O Graph zeigt Spikes
   - API Requests Rate zeigt Aktivität
   - Für Dokumentation verwenden

## Prometheus Datasource prüfen

Falls "No Data":

1. Gehe zu Configuration (⚙️) → Data Sources
2. Klicke auf "Prometheus"
3. URL sollte sein: `http://prometheus.monitoring.svc.cluster.local:9090`
4. Klicke "Save & Test" - sollte grünen Haken zeigen
5. Falls rot: Prüfe ob Prometheus läuft mit `kubectl get pods -n monitoring`
