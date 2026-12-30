"""WSGI entry point for the local ordering app and its public availability page."""

import errno
import os
import tempfile
from pathlib import Path

from flask import Flask, render_template


def unavailable_app():
    site = Flask(__name__, static_folder=None)

    @site.errorhandler(404)
    @site.errorhandler(405)
    def unavailable(_error):
        return render_template("unavailable.html"), 503, {"Cache-Control": "no-store"}

    return site


def has_hosted_storage():
    # Customer orders cannot be stored in a serverless function's temporary directory.
    data = Path("data").resolve()
    return (
        data.is_dir()
        and not data.is_relative_to(Path(tempfile.gettempdir()).resolve())
        and os.access(data, os.W_OK)
    )


hosted = os.environ.get("VERCEL") == "1"
if hosted and not has_hosted_storage():
    app = unavailable_app()
else:
    try:
        import ordering_app
    except OSError as error:
        if not hosted or error.errno not in (errno.EROFS, errno.EACCES):
            raise
        app = unavailable_app()
    else:
        app = ordering_app.app

        # Existing extensions import storage helpers through the original module.
        def __getattr__(name):
            return getattr(ordering_app, name)


if __name__ == "__main__":
    app.run(debug=not hosted, port=5001)
