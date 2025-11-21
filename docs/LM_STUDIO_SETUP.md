# LM Studio Setup-Anleitung

Diese Anleitung führt Sie durch die Einrichtung von ValueCell mit einer lokalen LM Studio-Instanz, sodass Sie keine Cloud-Anbieter benötigen.

## Inhaltsverzeichnis

1. [Voraussetzungen](#voraussetzungen)
2. [LM Studio Installation](#lm-studio-installation)
3. [Modell herunterladen](#modell-herunterladen)
4. [Lokalen Server starten](#lokalen-server-starten)
5. [Server-Verbindung überprüfen](#server-verbindung-überprüfen)
6. [ValueCell konfigurieren](#valuecell-konfigurieren)
7. [Agenten für LM Studio konfigurieren](#agenten-für-lm-studio-konfigurieren)
8. [Strategien mit LM Studio verwenden](#strategien-mit-lm-studio-verwenden)
9. [Fehlerbehebung](#fehlerbehebung)

## Voraussetzungen

### Software-Anforderungen

- **ValueCell Backend**: Python 3.12+ mit uv
- **LM Studio**: Version v0.2.20 oder neuer
- **System**: Windows, macOS oder Linux mit mindestens 8GB RAM
- **Speicher**: Mindestens 10GB freier Speicherplatz für Modelle

### Hardware-Empfehlungen

| Modellgröße | RAM | VRAM | CPU |
|-------------|-----|------|-----|
| 3B (Phi-2) | 8GB | 4GB | 4+ Cores |
| 7B (Mistral) | 16GB | 8GB | 6+ Cores |
| 13B (Llama) | 32GB | 12GB | 8+ Cores |

## LM Studio Installation

1. **LM Studio herunterladen**:
   ```bash
   # Besuchen Sie https://lmstudio.ai/
   # Laden Sie die passende Version für Ihr Betriebssystem herunter
   ```

2. **Installation**:
   - **Windows**: Führen Sie `LM-Studio-Setup.exe` aus
   - **macOS**: Öffnen Sie `LM-Studio.dmg` und ziehen Sie die App in Applications
   - **Linux**: Extrahieren Sie das `.AppImage` und machen Sie es ausführbar:
     ```bash
     chmod +x LM-Studio-*.AppImage
     ./LM-Studio-*.AppImage
     ```

## Modell herunterladen

1. **LM Studio starten** und den **Search** Tab öffnen

2. **Suchen Sie nach einem geeigneten Modell**:
   ```
   # Empfohlene Modelle für ValueCell:
   - mistral-7b-instruct-v0.2
   - llama-2-7b-chat
   - neural-chat-7b-v3-1
   - phi-2
   ```

3. **Modell herunterladen**:
   - Klicken Sie auf **Download**
   - Wählen Sie den **Q4_K_M** Quantisierungsgrad (gute Balance von Qualität/Größe)
   - Beispiel für Mistral 7B: ~4.1GB

## Lokalen Server starten

### Methode 1: GUI (empfohlen für Einsteiger)

1. **Chat Tab** in LM Studio öffnen
2. **Loaded Model**: Wählen Sie Ihr heruntergeladenes Modell
3. **Server Configuration**:
   - **Host**: `127.0.0.1` (Standard)
   - **Port**: `1234` (Standard)
   - **CORS**: Aktivieren (wichtig für Web-UI)
4. **Start Server** klicken

### Methode 2: CLI (für fortgeschrittene Benutzer)

```bash
# Server mit spezifischem Modell starten
lmstudio serve --model mistral-7b-instruct-v0.2 --port 1234 --host 127.0.0.1

# Server im Hintergrund starten
lmstudio serve --model mistral-7b-instruct-v0.2 --port 1234 --host 127.0.0.1 --background
```

## Server-Verbindung überprüfen

```bash
# Testen Sie die API-Verbindung mit curl
curl -X POST "http://127.0.0.1:1234/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer lm-studio-local" \
  -d '{
    "model": "local-model",
    "messages": [
      {"role": "user", "content": "Hallo, wer bist du?"}
    ],
    "temperature": 0.7
  }'

# Erwartete Antwort:
# {"id":"...","object":"chat.completion","created":...,"choices":[{"index":0,"message":{"role":"assistant","content":"Ich bin ein lokales Sprachmodell..."},"finish_reason":"stop"}],"usage":{"prompt_tokens":...,"completion_tokens":...,"total_tokens":...}}
```

## ValueCell konfigurieren

### 1. .env Datei einrichten

```bash
# ValueCell Projektverzeichnis
cd /path/to/valuecell
cp .env.example .env
```

Bearbeiten Sie `.env` und fügen Sie folgende Konfiguration hinzu:

```bash
# ============================================
# LM Studio Konfiguration
# ============================================

# LM Studio Server URL (anpassen falls anderer Port)
LM_STUDIO_BASE_URL=http://127.0.0.1:1234/v1

# API Key für lokale Server (beliebiger nicht-leerer String)
LM_STUDIO_API_KEY=lm-studio-local

# LM Studio als primären Provider festlegen
PRIMARY_PROVIDER=lmstudio

# Optional: Andere Provider deaktivieren
# OPENROUTER_API_KEY=
# GOOGLE_API_KEY=
# OPENAI_API_KEY=
```

### 2. Provider-Konfiguration überprüfen

Die LM Studio Konfiguration ist bereits in `python/configs/providers/lmstudio.yaml` vordefiniert:

```yaml
# Auszug aus lmstudio.yaml
name: "LM Studio"
connection:
  base_url: "${LM_STUDIO_BASE_URL:http://127.0.0.1:1234/v1}"
  api_key_env: "LM_STUDIO_API_KEY"

defaults:
  temperature: 0.7
  max_tokens: 2048
  top_p: 0.95

models:
  - id: "local-model"
    name: "Local Model"
    context_length: 4096
```

### 3. ValueCell starten

```bash
# Starten Sie die vollständige Anwendung
bash start.sh

# Oder unter Windows
.\start.ps1
```

## Agenten für LM Studio konfigurieren

### Research Agent

Methode 1: Umgebungsvariablen (empfohlen)

```bash
# Fügen Sie zur .env hinzu:
RESEARCH_AGENT_PROVIDER=lmstudio
RESEARCH_AGENT_MODEL_ID=local-model
RESEARCH_AGENT_TEMPERATURE=0.7
RESEARCH_AGENT_MAX_TOKENS=2048
```

Methode 2: YAML-Konfiguration bearbeiten

Bearbeiten Sie `python/configs/agents/research_agent.yaml`:

```yaml
models:
  primary:
    model_id: "local-model"  # Geändert von "google/gemini-2.5-flash"
    provider: "lmstudio"     # Geändert von "openrouter"
    parameters:
      temperature: 0.7
      max_tokens: 2048
```

### News Agent

```bash
# Fügen Sie zur .env hinzu:
NEWS_AGENT_PROVIDER=lmstudio
NEWS_AGENT_MODEL_ID=local-model
NEWS_AGENT_TEMPERATURE=0.3  # Niedriger für faktenbasierte Nachrichten
NEWS_AGENT_MAX_TOKENS=4096
```

Oder bearbeiten Sie `python/configs/agents/news_agent.yaml`:

```yaml
models:
  primary:
    model_id: "local-model"
    provider: "lmstudio"
    parameters:
      temperature: 0.3
      max_tokens: 4096
```

### Super Agent (Planner)

```bash
# Fügen Sie zur .env hinzu:
SUPER_AGENT_PROVIDER=lmstudio
SUPER_AGENT_MODEL_ID=local-model
```

## Strategien mit LM Studio verwenden

Für PromptBasedStrategyAgent müssen Sie die Model-Konfiguration im UserRequest angeben:

### Beispiel: Strategie mit LM Studio erstellen

```python
# Python Beispiel für Strategie-Erstellung
from valuecell.agents.common.trading.models import UserRequest, LLMModelConfig

# Konfiguration für LM Studio
model_config = LLMModelConfig(
    provider="lmstudio",
    model_id="local-model",
    api_key="lm-studio-local"  # oder aus Umgebungsvariable
)

# UserRequest mit LM Studio Konfiguration
request = UserRequest(
    symbol="BTC/USDT",
    exchange="binance",
    timeframe="1h",
    strategy_type="PromptBasedStrategy",
    llm_model_config=model_config,
    # ... andere Parameter
)
```

### Beispiel: JSON-Struktur für API

```json
{
  "symbol": "BTC/USDT",
  "exchange": "binance",
  "timeframe": "1h",
  "strategy_type": "PromptBasedStrategy",
  "llm_model_config": {
    "provider": "lmstudio",
    "model_id": "local-model",
    "api_key": "lm-studio-local"
  },
  "initial_capital": 10000,
  "max_leverage": 3.0
}
```

## Fehlerbehebung

### Port-Konflikte

**Problem**: `Port 1234 is already in use`

**Lösung**:
```bash
# Port in .env anpassen
LM_STUDIO_BASE_URL=http://127.0.0.1:1235/v1

# Oder anderen Port in LM Studio verwenden
```

### CORS-Fehler

**Problem**: `CORS policy: No 'Access-Control-Allow-Origin' header`

**Lösung**:
1. Stellen Sie sicher, dass CORS in LM Studio aktiviert ist
2. Verwenden Sie `127.0.0.1` statt `localhost` in der URL

### Authentifizierungsfehler

**Problem**: `401 Unauthorized`

**Lösung**:
```bash
# API Key überprüfen
curl -H "Authorization: Bearer lm-studio-local" http://127.0.0.1:1234/v1/models

# API Key in .env setzen
LM_STUDIO_API_KEY=lm-studio-local
```

### Modell nicht gefunden

**Problem**: `Model not found: local-model`

**Lösung**:
1. Stellen Sie sicher, dass ein Modell in LM Studio geladen ist
2. Überprüfen Sie den Modellnamen im Chat Tab:
   ```bash
   # Verfügbare Modelle auflisten
   curl -H "Authorization: Bearer lm-studio-local" http://127.0.0.1:1234/v1/models
   ```
3. Passen Sie `model_id` in der Konfiguration an

### Speicherprobleme

**Problem**: `Out of memory` bei großen Modellen

**Lösung**:
1. Kleinere Quantisierung verwenden (Q3_K_M statt Q4_K_M)
2. Kontextlänge reduzieren:
   ```yaml
   # In lmstudio.yaml
   models:
     - id: "local-model"
       context_length: 2048  # Reduziert von 4096
   ```

### Performance-Optimierung

Für bessere Performance mit lokalen Modellen:

```bash
# In .env für schnellere Antworten
RESEARCH_AGENT_TEMPERATURE=0.3      # Reduziert für deterministischere Antworten
RESEARCH_AGENT_MAX_TOKENS=1024     # Reduziert für kürzere Antworten
NEWS_AGENT_MAX_TOKENS=512          # Kurz für Nachrichten-Analysis
```

## Nützliche Befehle

### Server-Status prüfen
```bash
# Testen ob LM Studio läuft
curl -f http://127.0.0.1:1234/v1/models || echo "LM Studio nicht erreichbar"
```

### Logs überprüfen
```bash
# ValueCell Logs
tail -f logs/$(ls -t logs/ | head -1)/*.log

# LM Studio Logs (GUI: View → Logs)
```

### Modell-Wechsel
```bash
# Neues Modell laden (CLI)
lmstudio serve --model llama-2-13b-chat --port 1234

# Konfiguration anpassen
export RESEARCH_AGENT_MODEL_ID=llama-2-13b-chat
```

## Weiterführende Ressourcen

- [LM Studio Dokumentation](https://lmstudio.ai/docs)
- [ValueCell Configuration Guide](./CONFIGURATION_GUIDE.md)
- [Agent Development Guide](./CONTRIBUTE_AN_AGENT.md)
- [Community Discord](https://discord.com/invite/84Kex3GGAh)

---

**Hinweis**: LM Studio läuft lokal auf Ihrem Computer. Stellen Sie sicher, dass ausreichend RAM und Speicherplatz für die von Ihnen gewählten Modelle verfügbar sind. Für Produktionsanwendungen werden Cloud-Provider empfohlen.