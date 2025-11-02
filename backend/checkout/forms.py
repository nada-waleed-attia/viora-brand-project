from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Email, Length, Optional
try:
    from wtforms.fields import TelField  # WTForms >= 3
except Exception:
    from wtforms import StringField as TelField  # Fallback for older versions

class ShippingForm(FlaskForm):
    first_name = StringField('الاسم الأول', validators=[DataRequired(), Length(max=50)])
    last_name = StringField('الاسم الأخير', validators=[DataRequired(), Length(max=50)])
    email = StringField('البريد الإلكتروني', validators=[DataRequired(), Email()])
    phone = TelField('رقم الهاتف', validators=[DataRequired()])
    address = TextAreaField('العنوان', validators=[DataRequired()])
    city = StringField('المدينة', validators=[DataRequired(), Length(max=100)])
    country = StringField('الدولة', validators=[DataRequired(), Length(max=100)])
    postal_code = StringField('الرمز البريدي', validators=[DataRequired(), Length(max=20)])
    notes = TextAreaField('ملاحظات إضافية (اختياري)')
    save_info = BooleanField('حفظ معلومات الشحن للمرة القادمة')
    submit = SubmitField('متابعة إلى طريقة الدفع')

class PaymentForm(FlaskForm):
    card_number = StringField('رقم البطاقة', validators=[DataRequired(), Length(min=16, max=16)])
    card_holder = StringField('اسم صاحب البطاقة', validators=[DataRequired()])
    expiry_date = StringField('تاريخ الانتهاء (MM/YY)', validators=[
        DataRequired(),
        Length(min=5, max=5)
    ])
    cvv = StringField('CVV', validators=[DataRequired(), Length(min=3, max=4)])
    save_card = BooleanField('حفظ معلومات البطاقة للمرة القادمة')
    submit = SubmitField('إتمام الطلب')
