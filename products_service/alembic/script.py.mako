<%
import datetime
%>
"""${message}

Revision ID: ${up_revision if up_revision else "None"}
Revises: ${", ".join(revises) if revises else "None"}
Create Date: ${create_date if create_date else datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

"""
from alembic import op
import sqlalchemy as sa
import app.custom_types
import fastapi_storages
from fastapi_storages import FileSystemStorage
from fastapi_storages.integrations.sqlalchemy import FileType
% if include_object:
    ${include_object["display_imports"]}
% endif

# revision identifiers, used by Alembic.
revision = '${up_revision if up_revision else "None"}'
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}

def upgrade():
    ${upgrades if upgrades else "pass"}

def downgrade():
    ${downgrades if downgrades else "pass"}