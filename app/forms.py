from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, URL, Optional, Length, Regexp

STATUS_CHOICES = [
    ("NAO_VISUALIZADO", "Não visualizado"),
    ("VISUALIZADO", "Visualizado"),
]

class LinkForm(FlaskForm):
    titulo = StringField("Título", validators=[DataRequired(), Length(max=255)])
    site = StringField("Site", validators=[Optional(), Length(max=255)])
    duracao = StringField("Duração", validators=[Optional(), Length(max=50)])
    url = StringField("URL", validators=[DataRequired(), URL(require_tld=False), Length(max=2048)])
    sobre = StringField("Sobre", validators=[Optional(), Length(max=500)])
    data_visualizacao = StringField(
        "Data da visualização (DD/MM/AAAA)",
        validators=[
            Optional(),
            Regexp(r"^\d{2}/\d{2}/\d{4}$", message="Use o formato DD/MM/AAAA")
        ]
    )
    notas = TextAreaField("Anotações pessoais", validators=[Optional()])
    status = SelectField("Status", choices=STATUS_CHOICES, default="NAO_VISUALIZADO")
    submit = SubmitField("Salvar")
