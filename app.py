import os
from flask import Flask
from parking import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
