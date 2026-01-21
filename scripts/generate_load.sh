#!/bin/bash
# Generiere Last auf MinIO um Grafana-Metriken zu erzeugen

echo "🔥 Generiere Last auf MinIO..."

# Prüfe ob mc installiert ist
if ! command -v mc &> /dev/null; then
    echo "Installiere MinIO Client..."
    brew install minio/stable/mc 2>/dev/null || {
        echo "Bitte installiere mc manuell: brew install minio/stable/mc"
        exit 1
    }
fi

# Configure
mc alias set local http://localhost:19001 minioadmin minioadmin123 2>/dev/null

echo "📤 Lade Test-Dateien hoch..."
# Erstelle temporäre Dateien
for i in {1..20}; do
    dd if=/dev/urandom of=/tmp/testfile_$i.bin bs=1M count=5 2>/dev/null
    mc cp /tmp/testfile_$i.bin local/raw-images/ 2>/dev/null
    echo "  Uploaded testfile_$i.bin (5MB)"
    rm /tmp/testfile_$i.bin
done

echo "📥 Lade Dateien herunter..."
for i in {1..20}; do
    mc cat local/raw-images/testfile_$i.bin > /dev/null 2>&1
    echo "  Downloaded testfile_$i.bin"
done

echo "🗑️  Lösche Test-Dateien..."
mc rm --recursive --force local/raw-images/testfile_*.bin 2>/dev/null

echo ""
echo "✅ Fertig! Prüfe jetzt Grafana:"
echo "   http://localhost:13000"
echo "   Dashboard: Home → Dashboards → MinIO Performance Dashboard"
