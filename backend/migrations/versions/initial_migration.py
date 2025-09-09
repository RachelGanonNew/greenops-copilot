"""Initial migration

Revision ID: 0001
Revises: 
Create Date: 2024-09-01 08:15:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from sqlalchemy import Column, String, Float, DateTime, Enum, JSON, ForeignKey

# revision identifiers, used by Alembic.
revision = '0001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # Create enum types first
    transaction_source = sa.Enum('email', 'manual', 'bank_api', name='transactionsource')
    transaction_type = sa.Enum('groceries', 'shopping', 'transport', 'utilities', 'other', name='transactiontype')
    
    # Create the enum types in the database
    transaction_source.create(op.get_bind())
    transaction_type.create(op.get_bind())
    
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('email', sa.String(), nullable=False, index=True),
        sa.Column('name', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('sustainability_goals', sa.JSON(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )
    
    # Create transactions table
    op.create_table(
        'transactions',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), sa.ForeignKey('users.id'), nullable=False, index=True),
        sa.Column('amount', sa.Float(), nullable=False),
        sa.Column('currency', sa.String(), server_default='USD', nullable=False),
        sa.Column('merchant', sa.String(), nullable=False),
        sa.Column('category', sa.Enum('groceries', 'shopping', 'transport', 'utilities', 'other', 
                                     name='transactiontype', create_type=False), nullable=False),
        sa.Column('date', sa.DateTime(), nullable=False, index=True),
        sa.Column('source', sa.Enum('email', 'manual', 'bank_api', 
                                  name='transactionsource', create_type=False), nullable=False),
        sa.Column('raw_data', sa.JSON(), nullable=True),
        sa.Column('carbon_impact_kg', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    
    # Create carbon_footprints table
    op.create_table(
        'carbon_footprints',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('user_id', sa.String(), sa.ForeignKey('users.id'), nullable=False, index=True),
        sa.Column('date', sa.DateTime(), server_default=sa.text('now()'), nullable=False, index=True),
        sa.Column('total_kg', sa.Float(), nullable=False),
        sa.Column('by_category', sa.JSON(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    
    # Create sustainable_products table
    op.create_table(
        'sustainable_products',
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('name', sa.String(), nullable=False, index=True),
        sa.Column('category', sa.String(), nullable=False, index=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('carbon_footprint_kg', sa.Float(), nullable=True),
        sa.Column('alternatives', sa.JSON(), nullable=True),
        sa.Column('source', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes
    op.create_index('idx_transactions_user_date', 'transactions', ['user_id', 'date'])
    op.create_index('idx_carbon_footprints_user_date', 'carbon_footprints', ['user_id', 'date'])

def downgrade():
    # Drop tables in reverse order of creation
    op.drop_table('sustainable_products')
    op.drop_table('carbon_footprints')
    op.drop_table('transactions')
    op.drop_table('users')
    
    # Drop enum types
    op.execute("DROP TYPE IF EXISTS transactionsource")
    op.execute("DROP TYPE IF EXISTS transactiontype")
