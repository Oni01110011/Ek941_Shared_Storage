# MinIO Benchmark Methodiken

## Übersicht

Dieses Dokument beschreibt die verwendeten Benchmark-Methodiken zur Messung der MinIO-Performance.

## Benchmark-Typen

### 1. Sequentieller Benchmark

**Beschreibung**: Operationen werden nacheinander ausgeführt.

**Ablauf**:
1. PUT Phase: Alle Objekte nacheinander hochladen
2. GET Phase: Alle Objekte nacheinander herunterladen
3. DELETE Phase: Alle Objekte nacheinander löschen

**Gemessene Metriken**:
- Durchsatz (MB/s)
- IOPS (Operations per Second)
- Latenz pro Operation (ms)

**Verwendung**: Baseline für einzelne Operationen, kein paralleler Overhead.

### 2. Paralleler Benchmark

**Beschreibung**: Operationen werden mit mehreren Worker-Threads ausgeführt.

**Ablauf**:
1. ThreadPoolExecutor mit N Workers erstellen
2. PUT Phase: N parallele Uploads
3. GET Phase: N parallele Downloads
4. DELETE Phase: N parallele Löschungen

**Gemessene Metriken**:
- Aggregierter Durchsatz (MB/s)
- Aggregierte IOPS
- Durchschnittliche Latenz (beinhaltet Wartezeit)

**Verwendung**: Realistische Last, zeigt Skalierungsverhalten.

## Metriken-Definitionen

### Durchsatz (Throughput)

```
Durchsatz (MB/s) = Gesamt_Datenmenge_MB / Gesamt_Zeit_Sekunden
```

### IOPS (I/O Operations per Second)

```
IOPS = Anzahl_Erfolgreicher_Operationen / Gesamt_Zeit_Sekunden
```

### Latenz

- **Durchschnitt (avg)**: Summe aller Latenzen / Anzahl Operationen
- **Minimum (min)**: Schnellste Operation
- **Maximum (max)**: Langsamste Operation

## Testparameter

| Parameter | Standardwert | Beschreibung |
|-----------|--------------|--------------|
| `--objects` | 50 | Anzahl der Testobjekte |
| `--size` | 1024 KB | Größe pro Objekt |
| `--workers` | 10 | Parallele Threads |

## Benchmark-Kommandos

```bash
# Nur sequentiell
python benchmark.py --sequential --objects 100 --size 1024

# Nur parallel
python benchmark.py --parallel --objects 100 --size 1024 --workers 20

# Beide (Standard)
python benchmark.py --objects 50 --size 1024

# Mit JSON-Output
python benchmark.py --output results.json
```

## Interpretation der Ergebnisse

### Sequentiell vs. Parallel

| Sequentiell | Parallel |
|-------------|----------|
| Niedrige Latenz | Höhere Latenz durch Konkurrenz |
| Vorhersagbare Performance | Variablere Performance |
| Single-Client Szenario | Multi-Client Szenario |

### Erwartete Werte (lokales Minikube)

- PUT: 50-150 MB/s
- GET: 100-300 MB/s (schneller als PUT)
- DELETE: 500-1000 IOPS

### Einflussfaktoren

1. **Netzwerk**: Container-zu-Container vs. externe Zugriffe
2. **Storage Backend**: SSD vs. HDD, lokaler PVC
3. **CPU/Memory**: MinIO und Client-Ressourcen
4. **Objektgröße**: Kleine Objekte = hohe IOPS, große Objekte = hoher Durchsatz

## Grafana-Metriken

Während der Benchmarks werden folgende Prometheus-Metriken erfasst:

| Metrik | Beschreibung |
|--------|--------------|
| `minio_s3_traffic_received_bytes` | Eingehender Traffic |
| `minio_s3_traffic_sent_bytes` | Ausgehender Traffic |
| `minio_s3_requests_total` | Anzahl Requests |
| `minio_s3_requests_errors_total` | Fehlerhafte Requests |
| `minio_cluster_capacity_usable_*` | Speicherkapazität |

## Reproduzierbarkeit

Für vergleichbare Ergebnisse:

1. Leeres Benchmark-Bucket verwenden
2. Keine anderen Workloads während des Tests
3. Gleiche Objektgrößen und -anzahlen
4. Mehrere Durchläufe, Mittelwert bilden

## Vergleich mit HDFS

| Aspekt | MinIO | HDFS |
|--------|-------|------|
| Protokoll | S3 (REST) | HDFS Protocol |
| Minimum Cluster | 1 Node | 3 Nodes (HA) |
| Kleine Dateien | Effizient | Ineffizient (NameNode) |
| Streaming | Nicht optimal | Optimiert |
| Cloud-nativ | Ja | Nein |
