from flask import Flask, render_template

from config import DevelopmentConfig
from pomodoro.api.routes import create_timer_routes
from pomodoro.repositories.session_repository import InMemorySessionRepository
from pomodoro.services.timer_service import TimerService


def create_app(config_class=DevelopmentConfig):
	app = Flask(__name__)
	app.config.from_object(config_class)

	repository = InMemorySessionRepository()
	timer_service = TimerService(repository)

	app.register_blueprint(create_timer_routes(timer_service))

	@app.route("/")
	def index():
		return render_template("index.html")

	return app


if __name__ == "__main__":
	application = create_app()
	application.run(debug=True)
