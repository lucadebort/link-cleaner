#!/bin/bash
# Link Cleaner — Setup script
# Compila l'app e la installa in Applicazioni

set -e

echo "🧹 Link Cleaner — Setup"
echo ""

# Check Python 3
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 non trovato. Installalo con: brew install python3"
    exit 1
fi

echo "✅ Python 3 trovato: $(python3 --version)"

# Install dependencies
echo ""
echo "📦 Installazione dipendenze..."
pip3 install rumps py2app

# Build .app
echo ""
echo "🔨 Compilazione app..."
python3 setup.py py2app -A

echo ""
echo "✅ App compilata!"

# Move to Applications
APP_PATH="./dist/Link Cleaner.app"

if [ -d "$APP_PATH" ]; then
    cp -R "$APP_PATH" "/Applications/Link Cleaner.app" 2>/dev/null || {
        cp -R "$APP_PATH" "$HOME/Applications/Link Cleaner.app" 2>/dev/null || {
            echo "⚠️  Non riesco a copiare in Applicazioni."
            echo "   Trovi l'app in: $(pwd)/dist/Link Cleaner.app"
            echo "   Trascinala manualmente in Applicazioni."
        }
    }

    INSTALLED_PATH="/Applications/Link Cleaner.app"
    if [ ! -d "$INSTALLED_PATH" ]; then
        INSTALLED_PATH="$HOME/Applications/Link Cleaner.app"
    fi

    if [ -d "$INSTALLED_PATH" ]; then
        echo "✅ App installata in: ${INSTALLED_PATH}"

        echo ""
        read -p "Vuoi che si avvii automaticamente al login? (s/n) " -n 1 -r
        echo ""

        if [[ $REPLY =~ ^[Ss]$ ]]; then
            osascript -e "tell application \"System Events\" to make login item at end with properties {path:\"${INSTALLED_PATH}\", hidden:false}" 2>/dev/null && \
                echo "✅ Avvio automatico configurato!" || \
                echo "⚠️  Non sono riuscito a configurare l'avvio automatico. Puoi aggiungerlo manualmente da Impostazioni → Generali → Elementi login."
        fi

        echo ""
        echo "🧹 Fatto! Avvio Link Cleaner..."
        open "$INSTALLED_PATH"
    fi
else
    echo "❌ Errore nella compilazione. Controlla gli errori sopra."
    exit 1
fi

echo ""
echo "Vedrai l'icona 🧹 nella barra dei menu."
echo "Nessuna icona nel Dock, promesso."
