from agno.agent import Agent
from agno.tools.tavily import TavilyTools
from agno.models.openai import OpenAIChat
from email.message import EmailMessage
from datetime import datetime
from dotenv import load_dotenv
import os, smtplib, ssl, time
import locale

# Configura locale para português
try:
    locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
except:
    try:
        locale.setlocale(locale.LC_TIME, 'Portuguese_Brazil.1252')
    except:
        pass  # Mantém padrão se não conseguir configurar

load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
DESTINATARIOS = os.getenv("DESTINATARIOS").split(",")
HORA_ENVIO = os.getenv("SEND_AT", "08:00")  # HH:MM

def send_email_tool(subject: str, body: str):
    """Envia email usando Gmail SMTP com suporte a HTML"""
    try:
        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = ', '.join(DESTINATARIOS)
        
        # Detecta se é HTML e configura apropriadamente
        if body.strip().startswith('<!DOCTYPE html>') or body.strip().startswith('<html'):
            msg.set_content("Para visualizar esta newsletter, use um cliente de email que suporte HTML.")
            msg.add_alternative(body, subtype='html')
        else:
            msg.set_content(body, charset='utf-8')

        context = ssl.create_default_context()
        
        with smtplib.SMTP('smtp.gmail.com', 587, timeout=10) as smtp:
            smtp.ehlo()
            smtp.starttls(context=context)
            smtp.ehlo()
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(msg)
        
        return "✅ Email enviado com sucesso!"
    
    except smtplib.SMTPAuthenticationError:
        return "❌ Erro de autenticação. Verifique senha de App do Gmail."
    except Exception as e:
        return f"❌ Falha ao enviar email: {e}"


def criar_prompt_com_data():
    """Cria o prompt incluindo a data atual de forma explícita"""
    agora = datetime.now()
    
    # Formatos de data
    data_completa = agora.strftime("%d/%m/%Y")  # 20/01/2026
    data_extenso = agora.strftime("%d de %B de %Y")  # 20 de janeiro de 2026
    dia_semana = agora.strftime("%A")  # Segunda-feira
    
    # Importa o prompt base
    from prompt import prompt_pro_agente
    
    # Injeta a data no início do prompt de forma MUITO EXPLÍCITA
    prompt_final = f"""
=== INFORMAÇÕES DE CONTEXTO TEMPORAL ===
DATA DE HOJE: {data_completa}
DATA COMPLETA: {dia_semana}, {data_extenso}
DIA DA SEMANA: {dia_semana}
HORÁRIO ATUAL: {agora.strftime("%H:%M")} BRT

IMPORTANTE: 
- Use EXATAMENTE a data "{data_completa}" em todos os lugares onde aparece [DATA]
- Pesquise notícias de HOJE ({data_completa}) ou das últimas 24-48 horas
- No assunto do email, use: "💻 Dev Weekly - {data_completa} | Full-Stack, Cloud & IA"
- No título HTML, use: "Edição de {dia_semana}, {data_extenso}"

=== INSTRUÇÃO CRÍTICA DE PESQUISA ===
VOCÊ DEVE USAR A FERRAMENTA TavilyTools PARA PESQUISAR CONTEÚDO REAL.

Faça pelo menos 10-15 pesquisas como estas:
1. "React latest release 2026"
2. "Next.js new features January 2026"
3. "Node.js updates 2026"
4. "AWS new services 2026"
5. "OpenAI GPT-5 news 2026"
6. "Vercel deployment updates"
7. "Docker latest version 2026"
8. "TypeScript 5.x updates"
9. "Python 3.13 features"
10. "Tailwind CSS v4 news"
11. "GitHub Copilot updates 2026"
12. "Kubernetes news January 2026"
13. "Anthropic Claude updates"
14. "Supabase new features 2026"
15. "Prisma ORM updates 2026"

CADA ITEM DA NEWSLETTER DEVE TER:
- Título REAL de uma notícia/artigo que você encontrou
- Fonte REAL (nome do site/blog)
- URL COMPLETA e FUNCIONAL
- Descrição baseada no conteúdo REAL da notícia

NUNCA use placeholders como [URL], [Título], [Nome da Fonte].
Se não encontrar conteúdo suficiente, faça MAIS pesquisas até ter material real.

=== INÍCIO DO PROMPT PRINCIPAL ===

{prompt_pro_agente}
"""
    
    return prompt_final


# Configuração do agente
agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),  # Corrigido: gpt-4o-mini
    tools=[TavilyTools(), send_email_tool],
    debug_mode=True,  # Ative para ver o que está acontecendo
    markdown=True,
)


if __name__ == "__main__":
    print("=" * 60)
    print("🤖 SISTEMA DE NEWSLETTER FINANCEIRO AUTOMÁTICO")
    print("=" * 60)
    print(f"📧 Destinatários: {', '.join(DESTINATARIOS)}")
    print(f"⏰ Horário agendado: {HORA_ENVIO} BRT")
    print(f"📅 Fuso horário: America/Fortaleza")
    print("=" * 60)
    
    # Para TESTE IMEDIATO, descomente a linha abaixo:
    # prompt_final = criar_prompt_com_data()
    # agent.run(prompt_final)
    # exit()
    
    ultimo_envio = None

    while True:
        agora = datetime.now()
        hora_atual = agora.strftime("%H:%M")
        
        # Debug: mostra a hora a cada minuto
        if agora.second == 0:
            print(f"[{agora.strftime('%d/%m/%Y %H:%M:%S')}] Aguardando horário de envio...")

        if hora_atual == HORA_ENVIO and ultimo_envio != agora.date():
            print("\n" + "=" * 60)
            print(f"✅ HORÁRIO ATINGIDO! Executando newsletter de {agora.strftime('%d/%m/%Y')}")
            print("=" * 60 + "\n")

            try:
                # Cria prompt com data injetada
                prompt_final = criar_prompt_com_data()
                
                # Executa o agente
                agent.run(prompt_final)
                
                ultimo_envio = agora.date()
                print("\n" + "=" * 60)
                print(f"✅ Newsletter de {agora.strftime('%d/%m/%Y')} processada!")
                print("=" * 60 + "\n")
                
                # Aguarda 65 segundos para não executar novamente no mesmo minuto
                time.sleep(65)
            
            except Exception as e:
                print(f"\n❌ Erro ao processar newsletter: {e}\n")
                time.sleep(60)
        else:
            # Verifica a cada 30 segundos
            time.sleep(30)