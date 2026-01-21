# EK941 - Verteilte Dateisysteme mit MinIO

## Projektübersicht

Dieses Projekt demonstriert den Einsatz von **MinIO** als performanten Objektspeicher in einer verteilten Kubernetes-Umgebung. Es umfasst:

- **MinIO Deployment** auf Kubernetes (Minikube)
- **Image-Processing Workflow** (Upload → Transformation → Storage)
- **Performance Benchmarks** (Sequentiell & Parallel)
- **Monitoring mit Prometheus & Grafana**

## Architektur

```
┌─────────────────────────────────────────────────────────────────┐
│                        Kubernetes Cluster                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   ┌──────────────────┐     ┌──────────────────────────────┐    │
│   │   Namespace:     │     │      Namespace: monitoring   │    │
│   │     minio        │     │                              │    │
│   │                  │     │   ┌────────────┐             │    │
│   │  ┌────────────┐  │     │   │ Prometheus │◄────────────┼────┤
│   │  │   MinIO    │  │     │   └──────┬─────┘             │    │
│   │  │   Server   │──┼─────┼──────────┤                   │    │
│   │  └────────────┘  │     │          │                   │    │
│   │       ▲          │     │   ┌──────▼─────┐             │    │
│   │       │          │     │   │  Grafana   │             │    │
│   │  ┌────┴───────┐  │     │   │ Dashboard  │             │    │
│   │  │ Buckets:   │  │     │   └────────────┘             │    │
│   │  │ raw-images │  │     │                              │    │
│   │  │ processed- │  │     └──────────────────────────────┘    │
│   │  │   images   │  │                                         │
│   │  └────────────┘  │     ┌──────────────────────────────┐    │
│   │       ▲          │     │       Jobs:                  │    │
│   │       │          │     │  - image-processor           │    │
│   │  ┌────┴───────┐  │     │  - minio-benchmark           │    │
│   │  │ Image      │  │     └──────────────────────────────┘    │
│   │  │ Processor  │──┼─────────────────────────────────────────┤
│   │  └────────────┘  │                                         │
│   └──────────────────┘                                         │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Voraussetzungen

- Docker Desktop
- Minikube
- kubectl
- Helm (optional)

## Schnellstart

### 1. Kubernetes-Cluster starten

```bash
minikube start --cpus=4 --memory=4096 --driver=docker
```

### 2. MinIO deployen

```bash
kubectl apply -f k8s/minio/minio-standalone.yaml
```

### 3. Monitoring deployen

```bash
kubectl apply -f k8s/monitoring/prometheus.yaml
kubectl apply -f k8s/monitoring/grafana.yaml
```

### 4. Benchmark ausführen

```bash
# Docker-Image bauen (im minikube context)
eval $(minikube docker-env)
cd src && docker build -t minio-image-processor:latest .

# Benchmark starten
kubectl apply -f k8s/app/jobs.yaml

# Ergebnisse ansehen
kubectl logs -n minio job/minio-benchmark
```

## Zugriff auf Services

| Service | URL | Credentials |
|---------|-----|-------------|
| MinIO Console | http://192.168.49.2:30901 | minioadmin / minioadmin123 |
| MinIO API | http://192.168.49.2:30900 | minioadmin / minioadmin123 |
| Grafana | http://192.168.49.2:30300 | admin / admin123 |
| Prometheus | http://192.168.49.2:30090 | - |

> **Hinweis**: Falls die IP anders ist, mit `minikube ip` überprüfen.

## Benchmark-Ergebnisse

### Sequentieller Benchmark (50 Objekte × 1MB)

| Operation | Durchsatz | IOPS | Latenz (avg) |
|-----------|-----------|------|--------------|
| PUT | 103.12 MB/s | 103 ops/s | 7.31 ms |
| GET | 215.48 MB/s | 215 ops/s | 4.64 ms |
| DELETE | - | 925 ops/s | 1.08 ms |

### Paralleler Benchmark (50 Objekte × 1MB, 10 Workers)

| Operation | Durchsatz | IOPS | Latenz (avg) |
|-----------|-----------|------|--------------|
| PUT | 35.79 MB/s | 35 ops/s | 262.25 ms |
| GET | 62.96 MB/s | 62 ops/s | 150.49 ms |
| DELETE | - | 524 ops/s | 17.02 ms |

### Analyse

- **Sequentieller Modus**: Höherer Durchsatz pro Operation, niedrigere Latenz
- **Paralleler Modus**: Gesamtdurchsatz durch Parallelisierung, aber höhere Latenz pro Operation durch Ressourcen-Konkurrenz
- **GET > PUT**: Lesezugriffe sind schneller als Schreibzugriffe (erwartetes Verhalten)
- **DELETE sehr schnell**: Nur Metadaten-Operation, keine Datenübertragung

## Projektstruktur

```
EK941/
├── README.md                     # Diese Datei
├── k8s/
│   ├── minio/
│   │   └── minio-standalone.yaml # MinIO Deployment
│   ├── monitoring/
│   │   ├── prometheus.yaml       # Prometheus Config
│   │   └── grafana.yaml          # Grafana + Dashboard
│   └── app/
│       └── jobs.yaml             # Benchmark & Processor Jobs
├── src/
│   ├── image_processor.py        # Image-Processing Workflow
│   ├── benchmark.py              # Performance-Benchmark Tool
│   ├── requirements.txt          # Python Dependencies
│   └── Dockerfile                # Container-Image
└── docs/
    └── ...                       # Weitere Dokumentation
```

## MinIO Konzepte

### Was ist MinIO?

MinIO ist ein **hochperformanter, S3-kompatibler Objektspeicher**. Im Gegensatz zu traditionellen Dateisystemen:

| Aspekt | Dateisystem | Objektspeicher (MinIO) |
|--------|-------------|------------------------|
| Struktur | Hierarchisch (Ordner) | Flach (Buckets + Keys) |
| Zugriff | POSIX (read/write/seek) | REST API (GET/PUT/DELETE) |
| Skalierung | Vertikal (größere Disks) | Horizontal (mehr Nodes) |
| Metadaten | Begrenzt (Permissions) | Beliebig (Custom Headers) |

### Vorteile für verteilte Systeme

1. **Skalierbarkeit**: Horizontale Skalierung durch Hinzufügen von Nodes
2. **Ausfallsicherheit**: Erasure Coding verteilt Daten auf mehrere Drives
3. **S3-Kompatibilität**: Standard-API, viele Tools verfügbar
4. **Keine lokale Speicherung**: Verarbeitung kann auf beliebigen Nodes erfolgen

## Kompetenzabdeckung

### GK SYT9 - Network Storage
✅ Unterschiede netzwerkbasierter Speicherlösungen charakterisiert (NAS vs. SAN vs. Objektspeicher)
✅ MinIO als Objektspeicher in Kubernetes eingebunden

### GK SYT9 - Dateisysteme
✅ Replizierte und verteilte Dateisysteme verglichen
✅ MinIO für Image-Processing Szenario konfiguriert und betrieben

### EK SYT9 - Protokolle und Algorithmen
✅ S3-Protokoll demonstriert (PUT/GET/DELETE)
✅ Erasure Coding Konzept erklärt
✅ Performance-Metriken erhoben und analysiert

## Lizenz

Schulprojekt - TGM Wien
