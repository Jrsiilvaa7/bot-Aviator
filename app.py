import os
import threading
import time
from flask import Flask, jsonify
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By

app = Flask(__name__)

# Memória compartilhada do sistema
LIVE_DATA = {
    "resultados": [],
    "estrategia_ok": False
}

def verificar_estrategia(lista):
    if len(lista) < 4: 
        return False
    for numero in lista[:4]:
        if numero >= 2.0: 
            return False
    return True

def bot_aviator_worker():
    global LIVE_DATA
    print("Iniciando Robô em segundo plano...")
    
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')  # Obrigatorio para rodar em servidores gratuitos
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-blink-features=AutomationControlled')
    
    try:
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        print("Navegador em nuvem iniciado com sucesso!")
        
        driver.get('https://estrelabet.com/ptb/bet/main')
        time.sleep(6)
        
        # Ignorar Cookies se aparecer
        try:
            driver.find_element(By.XPATH, '//*[@id="cookies-bottom-modal"]/div/div[1]/a').click()
        except:
            pass

        # Realiza o Login automaticamente
        print("Realizando Login...")
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, '//*[@id="username"]'))).send_keys('SEU_USUARIO_AQUI')
        driver.find_element(By.XPATH, '//*[@id="password-login"]').send_keys('SUA_SENHA_AQUI')
        driver.find_element(By.XPATH, '//*[@id="header"]/div/div[1]/div/div[2]/app-login/form/div/div/div[2]/button').click()
        time.sleep(6)

        # Entra no Jogo
        print("Acessando Aviator...")
        driver.get('https://estrelabet.com/ptb/games/detail/casino/normal/7787')
        
        WebDriverWait(driver, 30).until(EC.presence_of_element_located((By.ID, 'gm-frm')))
        iframe = driver.find_element(By.ID, 'gm-frm')
        driver.switch_to.frame(iframe)
        print("Robô conectado ao painel de dados com sucesso!")

        while True:
            try:
                elemento = driver.find_element(By.CLASS_NAME, 'result-history')
                linhas = elemento.text.replace('x', '').split('\n')
                resultados_finais = []
                
                for linha in linhas:
                    if linha.strip():
                        try:
                            resultados_finais.append(float(linha.strip()))
                        except:
                            continue
                
                resultados_finais = resultados_finais[:14]
                
                if resultados_finais:
                    LIVE_DATA["resultados"] = resultados_finais
                    LIVE_DATA["estrategia_ok"] = verificar_estrategia(resultados_finais)
            except Exception:
                pass
            time.sleep(2)
            
    except Exception as e:
        print(f"Erro crítico no robô: {e}")

# Rota da API interna que alimenta a página
@app.route('/api/live')
def api_live():
    return jsonify(LIVE_DATA)

# Interface Gráfica Principal (Tudo em um só lugar)
@app.route('/')
def index():
    return """
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
      <meta charset="UTF-8">
      <meta name="viewport" content="width=device-width, initial-scale=1.0">
      <title>Master Aviator Pro</title>
      <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
      <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css" rel="stylesheet">
      <style>
        :root {
          --bg-main: #0b0c10; --bg-card: #14161f; --bg-nav: #1a1d29;
          --accent: #ff2f54; --green: #00e676; --muted: #94a3b8;
          --v-azul: #34b4ff; --v-roxo: #913ffc; --v-rosa: #c1175a;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { background: var(--bg-main); color: #f8fafc; font-family: 'Inter', sans-serif; padding-bottom: 90px; }
        header { background: var(--bg-card); padding: 15px 20px; display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(255,255,255,0.05); }
        header h1 { font-size: 1.1rem; font-weight: 800; display: flex; align-items: center; gap: 8px; }
        header h1 i { color: var(--accent); }
        .status { font-size: 0.75rem; font-weight: 700; padding: 4px 10px; border-radius: 20px; background: rgba(255,47,84,0.1); color: var(--accent); display: flex; align-items: center; gap: 6px; }
        .status.online { background: rgba(0,230,118,0.1); color: var(--green); }
        .container { max-width: 500px; margin: 20px auto; padding: 0 16px; }
        .alert-card { background: var(--bg-card); border-radius: 16px; padding: 20px; margin-bottom: 20px; text-align: center; border: 1px solid rgba(255,255,255,0.02); }
        .alert-card h2 { font-size: 0.8rem; color: var(--muted); text-transform: uppercase; margin-bottom: 10px; }
        .box-sinal { font-size: 1.3rem; font-weight: 800; color: var(--muted); padding: 12px; border-radius: 8px; background: rgba(255,255,255,0.02); }
        .box-sinal.ativo { background: linear-gradient(135deg, rgba(0,230,118,0.2), rgba(0,200,83,0.05)); color: var(--green); border: 1px solid rgba(0,230,118,0.3); animation: pulse 2s infinite; }
        @keyframes pulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.02); } }
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(65px, 1fr)); gap: 8px; background: var(--bg-card); padding: 15px; border-radius: 16px; }
        .badge { display: flex; justify-content: center; align-items: center; padding: 8px 0; border-radius: 6px; font-weight: 700; font-size: 0.85rem; }
        .azul { background: var(--v-azul); } .roxo { background: var(--v-roxo); } .rosa { background: var(--v-rosa); }
        .nav-b { position: fixed; bottom: 0; left:0; right:0; display: flex; justify-content: center; padding-bottom: 10px; background: linear-gradient(to top, var(--bg-main) 80%, transparent); }
        .nav-i { display: flex; width: 90%; max-width: 400px; background: var(--bg-nav); border-radius: 14px; padding: 8px; justify-content: space-around; border: 1px solid rgba(255,255,255,0.05); }
        .nav-btn { background: none; border: none; color: var(--muted); font-size: 0.65rem; display: flex; flex-direction: column; align-items: center; cursor: pointer; }
        .nav-btn.active { color: #fff; } .nav-btn i { font-size: 1.1rem; margin-bottom: 20px; }
      </style>
    </head>
    <body>
      <header>
        <h1><i class="bi bi-airplane-fill"></i> MASTER AVIATOR</h1>
        <div id="bot-status" class="status"><i class="bi bi-circle-fill"></i> Conectando ao Servidor...</div>
      </header>
      <div class="container">
        <div class="alert-card">
          <h2>Estratégia Ativa (4 Velas &lt; 2.00x)</h2>
          <div id="sinal" class="box-sinal">Analisando Mercado...</div>
        </div>
        <div style="font-size: 0.8rem; color: var(--muted); margin-bottom: 8px;"><i class="bi bi-clock-history"></i> Histórico de Entradas</div>
        <div id="historico" class="grid"></div>
      </div>
      <nav class="nav-b">
        <div class="nav-i">
          <button class="nav-btn"><i class="bi bi-house"></i>Início</button>
          <button class="nav-btn active"><i class="bi bi-lightning-charge"></i>Sinais</button>
          <button class="nav-btn"><i class="bi bi-gear"></i>Ajustes</button>
        </div>
      </nav>
      <script>
        async function atualizar() {
          try {
            const res = await fetch('/api/live');
            const data = await res.json();
            
            const b = document.getElementById('bot-status');
            b.className = "status online"; b.innerHTML = '<i class="bi bi-circle-fill"></i> Monitorando Ao Vivo';
            
            const h = document.getElementById('historico'); h.innerHTML = '';
            data.resultados.forEach(n => {
              const div = document.createElement('div');
              div.className = `badge ${n < 2.0 ? 'azul' : n < 10.0 ? 'roxo' : 'rosa'}`;
              div.innerText = n.toFixed(2) + 'x';
              h.appendChild(div);
            });
            
            const s = document.getElementById('sinal');
            if(data.estrategia_ok) { s.innerText = "ENTRADA CONFIRMADA!"; s.className = "box-sinal ativo"; }
            else { s.innerText = "Aguardando Padrão..."; s.className = "box-sinal"; }
          } catch {
            const b = document.getElementById('bot-status');
            b.className = "status"; b.innerHTML = '<i class="bi bi-circle-fill"></i> Servidor Offline';
          }
        }
        setInterval(atualizar, 2000); atualizar();
      </script>
    </body>
    </html>
    """

if __name__ == '__main__':
    # Inicializa o robô em segundo plano na nuvem
    threading.Thread(target=bot_aviator_worker, daemon=True).start()
    
    # Roda a aplicação Web
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)