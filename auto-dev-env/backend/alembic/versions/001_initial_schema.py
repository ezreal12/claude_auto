"""Initial schema with all entities

Revision ID: 001_initial_schema
Revises:
Create Date: 2026-06-07

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '001_initial_schema'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'facility',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('reminder_hours', postgresql.JSON(), nullable=False, server_default='[24, 3]'),
        sa.Column('cancellation_deadline_hours', sa.Integer(), nullable=False, server_default='2'),
        sa.Column('cancellation_deduct', postgresql.JSON(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_table(
        'staff',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('facility_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('role', sa.String(50), nullable=False, server_default='operator'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['facility_id'], ['facility.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email', name='uq_staff_email')
    )

    op.create_table(
        'member',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('facility_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('phone', sa.String(20), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['facility_id'], ['facility.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('facility_id', 'phone', name='uq_member_facility_phone')
    )

    op.create_table(
        'session_pass',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('member_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('facility_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('total_sessions', sa.Integer(), nullable=False),
        sa.Column('remaining_sessions', sa.Integer(), nullable=False),
        sa.Column('issued_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['facility_id'], ['facility.id'], ),
        sa.ForeignKeyConstraint(['member_id'], ['member.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_table(
        'booking',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('facility_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('member_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('trainer_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('scheduled_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('duration_minutes', sa.Integer(), nullable=False, server_default='60'),
        sa.Column('status', sa.String(50), nullable=False, server_default='scheduled'),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['facility_id'], ['facility.id'], ),
        sa.ForeignKeyConstraint(['member_id'], ['member.id'], ),
        sa.ForeignKeyConstraint(['trainer_id'], ['staff.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_table(
        'noshow_log',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('booking_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('session_pass_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('staff_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('processed_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['booking_id'], ['booking.id'], ),
        sa.ForeignKeyConstraint(['session_pass_id'], ['session_pass.id'], ),
        sa.ForeignKeyConstraint(['staff_id'], ['staff.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('booking_id', name='uq_noshow_booking')
    )

    op.create_table(
        'reminder_log',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('booking_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('channel', sa.String(50), nullable=False),
        sa.Column('scheduled_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('sent_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.String(50), nullable=False, server_default='pending'),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['booking_id'], ['booking.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('booking_id', 'scheduled_at', 'channel', name='uq_reminder_booking_channel')
    )

    op.create_table(
        'cancellation_log',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('booking_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('staff_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('reason', sa.String(255), nullable=True),
        sa.Column('session_deducted', postgresql.JSON(), nullable=False, server_default='false'),
        sa.Column('cancelled_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['booking_id'], ['booking.id'], ),
        sa.ForeignKeyConstraint(['staff_id'], ['staff.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    # Create indexes
    op.create_index('ix_booking_facility_id', 'booking', ['facility_id'])
    op.create_index('ix_booking_member_id', 'booking', ['member_id'])
    op.create_index('ix_booking_trainer_id', 'booking', ['trainer_id'])
    op.create_index('ix_booking_scheduled_at', 'booking', ['scheduled_at'])
    op.create_index('ix_member_facility_id', 'member', ['facility_id'])
    op.create_index('ix_session_pass_member_id', 'session_pass', ['member_id'])
    op.create_index('ix_reminder_log_booking_id', 'reminder_log', ['booking_id'])
    op.create_index('ix_reminder_log_status', 'reminder_log', ['status'])
    op.create_index('ix_staff_facility_id', 'staff', ['facility_id'])


def downgrade() -> None:
    op.drop_index('ix_staff_facility_id', table_name='staff')
    op.drop_index('ix_reminder_log_status', table_name='reminder_log')
    op.drop_index('ix_reminder_log_booking_id', table_name='reminder_log')
    op.drop_index('ix_session_pass_member_id', table_name='session_pass')
    op.drop_index('ix_member_facility_id', table_name='member')
    op.drop_index('ix_booking_scheduled_at', table_name='booking')
    op.drop_index('ix_booking_trainer_id', table_name='booking')
    op.drop_index('ix_booking_member_id', table_name='booking')
    op.drop_index('ix_booking_facility_id', table_name='booking')
    op.drop_table('cancellation_log')
    op.drop_table('reminder_log')
    op.drop_table('noshow_log')
    op.drop_table('booking')
    op.drop_table('session_pass')
    op.drop_table('member')
    op.drop_table('staff')
    op.drop_table('facility')
