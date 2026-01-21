#!/bin/bash
# Port-Forward Script für MinIO und Grafana
# Dieses Script muss im eigenen Terminal laufen bleiben

echo "🚀 Starte Port-Forwards für MinIO und Grafana..."
echo ""

# Stoppe alte Port-Forwards
killall kubectl 2>/dev/null

# Warte kurz
sleep 2

# Starte Port-Forwards im Hintergrund
kubectl port-forward -n minio svc/minio 19001:9001 > /dev/null 2>&1 &
MINIO_PID=$!

kubectl port-forward -n monitoring svc/grafana 13000:3000 > /dev/null 2>&1 &
GRAFANA_PID=$!

kubectl port-forward -n monitoring svc/prometheus 19090:9090 > /dev/null 2>&1 &
PROM_PID=$!

# Warte auf Verbindung
sleep 3

# Prüfe ob Services laufen
echo "📡 Teste Verbindungen..."
if curl -s -o /dev/null -w "%{http_code}" http://localhost:19001 | grep -q "200"; then
    echo "✅ MinIO Console: http://localhost:19001"
    echo "   User: minioadmin"
    echo "   Pass: minioadmin123"
else
    echo "❌ MinIO nicht erreichbar"
fi

if curl -s -o /dev/null -w "%{http_code}" http://localhost:13000 | grep -q "200"; then
    echo "✅ Grafana: http://localhost:13000"
    echo "   User: admin"
    echo "   Pass: admin123"
else
    echo "❌ Grafana nicht erreichbar"
fi

if curl -s -o /dev/null -w "%{http_code}" http://localhost:19090 | grep -q "200"; then
    echo "✅ Prometheus: http://localhost:19090"
else
    echo "❌ Prometheus nicht erreichbar"
fi

echo ""
echo "⚠️  WICHTIG: Dieses Terminal muss offen bleiben!"
echo "   Drücke Ctrl+C zum Beenden"
echo ""
echo "PIDs: MinIO=$MINIO_PID Grafana=$GRAFANA_PID Prometheus=$PROM_PID"

# Trap für sauberes Cleanup
trap "echo ''; echo '🛑 Stoppe Port-Forwards...'; kill $MINIO_PID $GRAFANA_PID $PROM_PID 2>/dev/null; exit" INT TERM

# Warte endlos
wait
