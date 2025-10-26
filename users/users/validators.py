import re

from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _
import phonenumbers


def validate_phone(value):
    """Phone number Validator"""

    try:
        parsed_number = phonenumbers.parse(value, None)
        if not phonenumbers.is_valid_number(parsed_number):
            raise ValidationError(_('Incorrect phone number.'))
    except phonenumbers.NumberParseException as e:
        raise ValidationError(e)
