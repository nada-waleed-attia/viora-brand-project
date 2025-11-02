from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, SelectField, DecimalField, IntegerField
from wtforms.validators import DataRequired, Email, Length, Optional, NumberRange
from flask_wtf.file import FileField, FileAllowed

class ContactForm(FlaskForm):
    """Contact form."""
    name = StringField('Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    subject = StringField('Subject', validators=[DataRequired(), Length(max=200)])
    message = TextAreaField('Message', validators=[DataRequired(), Length(min=10, max=1000)])
    submit = SubmitField('Send Message')

class ProductFilterForm(FlaskForm):
    """Product filter form for the shop page."""
    category = SelectField('Category', coerce=int, validators=[Optional()])
    sort_by = SelectField('Sort By', 
                         choices=[
                             ('newest', 'Newest'),
                             ('price_low', 'Price: Low to High'),
                             ('price_high', 'Price: High to Low'),
                             ('name_asc', 'Name: A to Z'),
                             ('name_desc', 'Name: Z to A')
                         ],
                         default='newest')
    submit = SubmitField('Apply Filters')

class ReviewForm(FlaskForm):
    """Product review form."""
    rating = SelectField('Rating', 
                        choices=[(1, '1 Star'), (2, '2 Stars'), (3, '3 Stars'), 
                                (4, '4 Stars'), (5, '5 Stars')],
                        coerce=int,
                        validators=[DataRequired()])
    comment = TextAreaField('Review', validators=[DataRequired(), Length(min=10, max=1000)])
    submit = SubmitField('Submit Review')

class ProfileForm(FlaskForm):
    """User profile form."""
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=50)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone', validators=[Optional(), Length(max=20)])
    address = TextAreaField('Address', validators=[Optional(), Length(max=500)])
    avatar = FileField('Profile Picture', 
                      validators=[
                          FileAllowed(['jpg', 'png', 'jpeg'], 'Images only!')
                      ])
    submit = SubmitField('Update Profile')
