from flask_wtf import FlaskForm
from wtforms import StringField,PasswordField,SubmitField,BooleanField
from wtforms.validators import DataRequired,Email,EqualTo,Length

class Registerform(FlaskForm):
    username=StringField('username',validators=[DataRequired(),Length(min=4,max=14)])
    email=StringField('email',validators=[DataRequired(),Email()])
    password=PasswordField('password',validators=[DataRequired(),Length(min=6,max=14)])
    confirm_password=PasswordField('confirm_password',validators=[DataRequired(),EqualTo('password')])
    is_admin = BooleanField('Register as Admin')
    submit=SubmitField('Register')

class loginform(FlaskForm):
    email=StringField('Email',validators=[DataRequired(),Email()])
    password=PasswordField('password',validators=[DataRequired()])
    submit=SubmitField('Login')

