import os

from website import create_app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1" and not os.environ.get("RENDER")
    app.run(debug=debug, host="0.0.0.0", port=port)
