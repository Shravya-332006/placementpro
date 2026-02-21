import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'hackathon_secret_123'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///placement_pro.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Mail settings (configure via environment variables)
    MAIL_SERVER = os.environ.get('MAIL_SERVER')
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'True').lower() in ('1', 'true', 'yes')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER') or MAIL_USERNAME