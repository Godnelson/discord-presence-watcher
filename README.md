# Discord Presence Watcher

Bot em Python que monitora usuários específicos em um servidor Discord
e envia alertas quando eles ficam online, idle, dnd ou offline.

## 🚀 Funcionalidades
- Monitoramento por Presence Update (event-driven)
- Anti-spam (só alerta quando o status muda)
- Configuração via `.env`
- Código simples, limpo e ideal para portfólio

## ⚠️ Requisitos
No Discord Developer Portal:
- Enable **Presence Intent**
- Enable **Server Members Intent**

## ▶️ Como rodar
```bash
cp .env.example .env
pip install -U pip
pip install .
python app/main.py
