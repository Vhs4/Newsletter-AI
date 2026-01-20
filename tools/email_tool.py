from email.message import EmailMessage
from dotenv import load_dotenv
import os, smtplib

load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
DESTINATARIOS = ["vhszera44444@gmail.com", "vhszera4444@gmail.com"]

def send_email_tool(subject: str, body: str):
    try:
        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = ', '.join(DESTINATARIOS)
        msg.set_content(body, charset='utf-8')

        with smtplib.SMTP('smtp.gmail.com', 587) as smtp:
            smtp.starttls()
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(msg)
        
        return "Email enviado com sucesso!"
    except Exception as e:
        return f"Falha ao enviar email: {e}"
    
if __name__ == "__main__":
    subject = "Teste de Envio de Email"
    body = "Este é um email de teste enviado pelo send_email_tool."
    print(send_email_tool(subject, body))