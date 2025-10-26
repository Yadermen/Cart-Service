import os
from io import BytesIO
from smtplib import SMTPException

from PIL import ImageFont, Image, ImageDraw
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.utils.translation import gettext_lazy as _
from rest_framework import exceptions

from config import settings
from config import constants


def send_confirmation_code(email_to, target, code):
    """Sending email with a confirmation code
    during registration or password recovery"""

    if target == constants.TARGET_REGISTRATION:
        subject = _('Confirm Your Email Address')
        html_message = render_to_string(
            'registration_template.html', {
                'code': code,
                'tm': int(constants.CONFIRMATION_CODE_TIMEOUT / 60),
                'service_name': constants.SERVICE_NAME,
            }
        )
    elif target == constants.TARGET_PASSWORD_RECOVERY:
        subject = _('Password Recovery')
        html_message = render_to_string(
            'password_recovery_template.html', {
                'code': code,
                'tm': int(constants.CONFIRMATION_CODE_TIMEOUT / 60),
                'service_name': constants.SERVICE_NAME,
            }
        )
    else:
        raise exceptions.ValidationError(
            {'confirmation_code': _('Wrong value of the target field.')},
            code=400
        )

    plain_message = strip_tags(html_message)

    try:
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[email_to],
            html_message=html_message,
        )
    except SMTPException as err:
        print(err)  # add logging


def create_avatar(initials):
    """Create default user avatar"""

    size = (200, 200)
    border_size = 5
    bg_color = (255, 255, 255, 0)
    circle_fill_color = (255, 255, 255, 0)
    circle_border_color = (70, 70, 70)
    text_color = (70, 70, 70)
    font_path = os.path.join(settings.BASE_DIR, 'users', 'data', 'fonts', 'arial.ttf')
    font_size = int(size[0] / 2.3)
    font = ImageFont.truetype(font_path, font_size)

    image = Image.new('RGBA', size, bg_color)
    draw = ImageDraw.Draw(image)
    draw.ellipse([(0, 0), size], fill=circle_fill_color, outline=circle_border_color, width=border_size)

    text_bbox = draw.textbbox((0, 0), initials, font=font)
    text_x = (size[0] - (text_bbox[2] - text_bbox[0])) // 2
    text_y = (size[1] - (text_bbox[3] - text_bbox[1])) // 2
    draw.text((text_x, text_y), initials, fill=text_color, font=font)

    thumb_io = BytesIO()
    image.save(thumb_io, format='PNG')
    thumb_io.seek(0)

    return thumb_io
