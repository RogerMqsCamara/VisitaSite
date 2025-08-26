from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date

db = SQLAlchemy()

class Link(db.Model):
    __tablename__ = "links"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(255), nullable=False, index=True)
    site = db.Column(db.String(255), index=True)
    duracao = db.Column(db.String(50))
    url = db.Column(db.String(2048), nullable=False)
    sobre = db.Column(db.String(500))
    data_visualizacao = db.Column(db.Date, nullable=True, index=True)
    notas = db.Column(db.Text)
    status = db.Column(db.String(20), default="NAO_VISUALIZADO", index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "titulo": self.titulo,
            "site": self.site,
            "duracao": self.duracao,
            "url": self.url,
            "sobre": self.sobre,
            "data_visualizacao": self.data_visualizacao.strftime("%d/%m/%Y") if self.data_visualizacao else "",
            "notas": self.notas,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

def _fmt_date_br(d: date | None) -> str:
    if not d:
        return ""
    return d.strftime("%d/%m/%Y")

def register_jinja_filters(app):
    app.jinja_env.filters["date_br"] = _fmt_date_br
