import smtplib
import json
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage

def send_email(sender_email, sender_password, receiver_email, subject, message, image=None):
    # Setup the MIME
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = subject

    # Attach the message to the email
    msg.attach(MIMEText(message, 'plain'))

    if image != None:
        image_mime = MIMEImage(image.getvalue())
        image_mime.add_header('Content-Disposition', 'attachment', filename='image.png')
        msg.attach(image_mime)

    server = None  # Initialize server variable
    try:
        # Create SMTP session
        server = smtplib.SMTP('smtp.gmail.com', 587)
        # Enable TLS encryption
        server.starttls()
        # Login to the SMTP server
        server.login(sender_email, sender_password)
        # Send email
        server.sendmail(sender_email, receiver_email.split(","), msg.as_string())
        print("Email sent successfully!")
    except Exception as e:
        print("Failed to send email. Error:", str(e))
    finally:
        # Terminate the SMTP session if it was started
        if server:
            server.quit()
