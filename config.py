import os

basedir = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(basedir, 'instance')
os.makedirs(INSTANCE_DIR, exist_ok=True)

class Config:
    SECRET_KEY                     = os.environ.get('SECRET_KEY', 'dev-key-2025')
    SQLALCHEMY_DATABASE_URI        = os.environ.get('DATABASE_URL', 'sqlite:///bagshop.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER                  = os.path.join(
                                       os.path.abspath(os.path.dirname(__file__)),
                                       'app', 'static', 'images'
                                     )
    RAZORPAY_KEY_ID                = os.environ.get('RAZORPAY_KEY_ID', '')
    RAZORPAY_KEY_SECRET            = os.environ.get('RAZORPAY_KEY_SECRET', '')
    MAIL_SERVER                    = 'smtp.gmail.com'
    MAIL_PORT                      = 587
    MAIL_USE_TLS                   = True
    MAIL_USERNAME                  = os.environ.get('MAIL_USERNAME', '')
    MAIL_PASSWORD                  = os.environ.get('MAIL_PASSWORD', '')
    MAIL_DEFAULT_SENDER            = os.environ.get('MAIL_USERNAME', '')