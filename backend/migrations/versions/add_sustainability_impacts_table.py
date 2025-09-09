"""Add sustainability_impacts table

Revision ID: 1234abcd5678
Revises: 
Create Date: 2025-09-02 01:45:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '1234abcd5678'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # Create sustainability_impacts table
    op.create_table(
        'sustainability_impacts',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('transaction_id', sa.String(), nullable=False),
        sa.Column('carbon_footprint_kg', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('water_usage_liters', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('waste_generated_kg', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('is_eco_friendly', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('eco_rating', sa.Float(), nullable=True),
        sa.Column('sustainability_notes', sa.Text(), nullable=True),
        sa.Column('certifications', postgresql.JSONB(astext_type=sa.Text()), server_default='[]', nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), onupdate=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['transaction_id'], ['transactions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('transaction_id')
    )
    
    # Add index on transaction_id for faster lookups
    op.create_index(op.f('ix_sustainability_impacts_transaction_id'), 'sustainability_impacts', ['transaction_id'], unique=False)
    
    # Update transactions table to add relationship
    op.add_column('transactions', sa.Column('sustainability_impact_id', sa.String(), nullable=True))
    op.create_foreign_key(
        'fk_transactions_sustainability_impact_id',
        'transactions', 'sustainability_impacts',
        ['sustainability_impact_id'], ['id'],
        ondelete='SET NULL'
    )

def downgrade():
    # Drop the foreign key constraint first
    op.drop_constraint('fk_transactions_sustainability_impact_id', 'transactions', type_='foreignkey')
    
    # Drop the sustainability_impact_id column
    op.drop_column('transactions', 'sustainability_impact_id')
    
    # Drop the sustainability_impacts table
    op.drop_table('sustainability_impacts')
