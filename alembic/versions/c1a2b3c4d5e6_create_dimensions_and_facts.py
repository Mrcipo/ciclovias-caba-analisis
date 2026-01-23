"""
Create dimensions and facts tables for ETAPA 3.

Revision ID: c1a2b3c4d5e6
Revises: b35431ef21ec
Create Date: 2026-01-22 01:30:00
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c1a2b3c4d5e6'
down_revision: Union[str, Sequence[str], None] = 'b35431ef21ec'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create dim_comuna
    op.create_table(
        'dim_comuna',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('comuna_code', sa.String(length=10), nullable=False),
        sa.Column('comuna_name', sa.String(length=100), nullable=False),
        sa.Column('is_valid', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('comuna_code'),
        sa.Index('ix_dim_comuna_id', 'id'),
        sa.Index('ix_dim_comuna_comuna_code', 'comuna_code'),
    )

    # Create dim_barrio
    op.create_table(
        'dim_barrio',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('barrio_name', sa.String(length=100), nullable=False),
        sa.Column('comuna_code', sa.String(length=10), nullable=True),
        sa.Column('is_valid', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['comuna_code'], ['dim_comuna.comuna_code'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('barrio_name'),
        sa.Index('ix_dim_barrio_id', 'id'),
        sa.Index('ix_dim_barrio_barrio_name', 'barrio_name'),
    )

    # Create dim_calle
    op.create_table(
        'dim_calle',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('calle_nombre', sa.String(length=255), nullable=False),
        sa.Column('tipo_calle', sa.String(length=50), nullable=True),
        sa.Column('sentido', sa.String(length=50), nullable=True),
        sa.Column('cod_sentido', sa.String(length=10), nullable=True),
        sa.Column('lado_ciclo', sa.String(length=10), nullable=True),
        sa.Column('red_transporte_pesado', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('calle_nombre'),
        sa.Index('ix_dim_calle_id', 'id'),
        sa.Index('ix_dim_calle_calle_nombre', 'calle_nombre'),
    )

    # Create dim_bicisenda_type
    op.create_table(
        'dim_bicisenda_type',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('type_name', sa.String(length=100), nullable=False),
        sa.Column('type_code', sa.String(length=50), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_operational', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('type_code'),
        sa.UniqueConstraint('type_name'),
        sa.Index('ix_dim_bicisenda_type_id', 'id'),
    )

    # Create dim_ciclo_observacion
    op.create_table(
        'dim_ciclo_observacion',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('observation_text', sa.String(length=500), nullable=False),
        sa.Column('observation_category', sa.String(length=100), nullable=True),
        sa.Column('severity', sa.String(length=20), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('observation_text'),
        sa.Index('ix_dim_ciclo_observacion_id', 'id'),
    )

    # Create fact_ciclovias_segments
    op.create_table(
        'fact_ciclovias_segments',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('dim_calle_id', sa.Integer(), nullable=False),
        sa.Column('dim_comuna_id', sa.Integer(), nullable=True),
        sa.Column('dim_barrio_id', sa.Integer(), nullable=True),
        sa.Column('dim_bicisenda_type_id', sa.Integer(), nullable=True),
        sa.Column('dim_ciclo_observacion_id', sa.Integer(), nullable=True),
        sa.Column('staging_id', sa.Integer(), nullable=False),
        sa.Column('run_id', sa.String(length=50), nullable=False),
        sa.Column('length_km', sa.Float(), nullable=True),
        sa.Column('observation_notes', sa.Text(), nullable=True),
        sa.Column('is_operational', sa.Boolean(), nullable=True),
        sa.Column('construction_date', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['dim_calle_id'], ['dim_calle.id'], ),
        sa.ForeignKeyConstraint(['dim_comuna_id'], ['dim_comuna.id'], ),
        sa.ForeignKeyConstraint(['dim_barrio_id'], ['dim_barrio.id'], ),
        sa.ForeignKeyConstraint(['dim_bicisenda_type_id'], ['dim_bicisenda_type.id'], ),
        sa.ForeignKeyConstraint(['dim_ciclo_observacion_id'], ['dim_ciclo_observacion.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_fact_ciclovias_segments_id', 'id'),
        sa.Index('ix_fact_ciclovias_segments_dim_calle_id', 'dim_calle_id'),
        sa.Index('ix_fact_ciclovias_segments_dim_comuna_id', 'dim_comuna_id'),
        sa.Index('ix_fact_ciclovias_segments_dim_barrio_id', 'dim_barrio_id'),
        sa.Index('ix_fact_ciclovias_segments_staging_id', 'staging_id'),
        sa.Index('ix_fact_ciclovias_segments_run_id', 'run_id'),
    )


def downgrade() -> None:
    op.drop_table('fact_ciclovias_segments')
    op.drop_table('dim_ciclo_observacion')
    op.drop_table('dim_bicisenda_type')
    op.drop_table('dim_calle')
    op.drop_table('dim_barrio')
    op.drop_table('dim_comuna')
