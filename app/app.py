from flask import Flask
from dotenv import load_dotenv
import os

app = Flask(__name__)

#  Load envs
load_dotenv()
host = os.getenv("servername")
oracle_user = os.getenv("DBUSER")
calypso_user = os.getenv("CALYPSOUSER")

users = [host,oracle_user,calypso_user]
if_datas = ["B737-800", "A350-900", "B777-200ER"]

@app.route('/')
def helloworld():
    return '<h1>CI/CD works</h1>'

@app.route('/users')
def user_data():
    return users

@app.route('/infinte-flight')
def if_data():
    return if_datas

@app.route('/health')
def health():
    return "App is Up"