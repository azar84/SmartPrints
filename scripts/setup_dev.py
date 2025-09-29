#!/usr/bin/env python3
"""
Development environment setup script for SmartPrints.

This script sets up the complete development environment including:
- Database initialization
- Service registration
- Sample data creation
- Health checks
"""

import asyncio
import sys
import os
from pathlib import Path
from typing import Dict, Any

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from services.shared.config import get_settings
from services.shared.logging import setup_logging, get_logger
from services.shared.database import DatabaseManager


class DevelopmentSetup:
    """Development environment setup manager."""
    
    def __init__(self):
        self.settings = get_settings()
        self.logger = get_logger(__name__)
        self.db_manager: DatabaseManager = None
    
    async def setup_database(self) -> None:
        """Set up database tables and initial data."""
        self.logger.info("Setting up database...")
        
        try:
            # Initialize database manager
            self.db_manager = DatabaseManager(self.settings.database.url)
            await self.db_manager.connect()
            
            # Create tables
            await self._create_tables()
            
            # Insert initial data
            await self._insert_initial_data()
            
            self.logger.info("Database setup completed successfully")
            
        except Exception as e:
            self.logger.error(f"Database setup failed: {e}")
            raise
    
    async def _create_tables(self) -> None:
        """Create database tables."""
        self.logger.info("Creating database tables...")
        
        # SQL statements for creating tables (split for asyncpg compatibility)
        create_statements = [
            # Projects table
            """CREATE TABLE IF NOT EXISTS projects (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                name VARCHAR(255) NOT NULL,
                address TEXT NOT NULL,
                municipality VARCHAR(255),
                zoning VARCHAR(50),
                status VARCHAR(50) DEFAULT 'draft',
                workflow_id VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",
            
            # Artifacts table
            """CREATE TABLE IF NOT EXISTS artifacts (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                project_id UUID NOT NULL REFERENCES projects(id),
                agent_id VARCHAR(50) NOT NULL,
                artifact_type VARCHAR(100) NOT NULL,
                version VARCHAR(20) NOT NULL,
                data JSONB NOT NULL,
                status VARCHAR(50) DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",
            
            # Workflow states table
            """CREATE TABLE IF NOT EXISTS workflow_states (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                workflow_id VARCHAR(255) NOT NULL UNIQUE,
                project_id UUID NOT NULL REFERENCES projects(id),
                current_step VARCHAR(100),
                status VARCHAR(50) DEFAULT 'pending',
                progress INTEGER DEFAULT 0,
                metadata JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",
            
            # Agent metrics table
            """CREATE TABLE IF NOT EXISTS agent_metrics (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                agent_id VARCHAR(50) NOT NULL,
                request_count INTEGER DEFAULT 0,
                success_count INTEGER DEFAULT 0,
                failure_count INTEGER DEFAULT 0,
                avg_processing_time FLOAT DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",
            
            # Project documents table
            """CREATE TABLE IF NOT EXISTS project_documents (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                project_id UUID NOT NULL REFERENCES projects(id),
                document_type VARCHAR(50) DEFAULT 'survey_pdf' CHECK (document_type IN ('survey_pdf', 'zoning_document', 'site_plan', 'elevation', 'other')),
                filename VARCHAR(255) NOT NULL,
                original_filename VARCHAR(255) NOT NULL,
                file_type VARCHAR(100) NOT NULL,
                file_size INTEGER NOT NULL,
                file_data TEXT NOT NULL,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",
            
            # Create indexes
            "CREATE INDEX IF NOT EXISTS idx_projects_status ON projects(status)",
            "CREATE INDEX IF NOT EXISTS idx_artifacts_project_id ON artifacts(project_id)",
            "CREATE INDEX IF NOT EXISTS idx_artifacts_agent_id ON artifacts(agent_id)",
            "CREATE INDEX IF NOT EXISTS idx_workflow_states_workflow_id ON workflow_states(workflow_id)",
            "CREATE INDEX IF NOT EXISTS idx_agent_metrics_agent_id ON agent_metrics(agent_id)",
            "CREATE INDEX IF NOT EXISTS idx_project_documents_project_id ON project_documents(project_id)"
        ]
        
        # Migration statements for existing databases
        migration_statements = [
            # Add zoning column to existing projects table (if it doesn't exist)
            """
            DO $$
            BEGIN
                IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                              WHERE table_name = 'projects' AND column_name = 'zoning') THEN
                    ALTER TABLE projects ADD COLUMN zoning VARCHAR(50);
                END IF;
            END
            $$;
            """,
            # Add document_type column to existing project_documents table (if it doesn't exist)
            """
            DO $$
            BEGIN
                IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                              WHERE table_name = 'project_documents' AND column_name = 'document_type') THEN
                    ALTER TABLE project_documents ADD COLUMN document_type VARCHAR(50) DEFAULT 'survey_pdf' CHECK (document_type IN ('survey_pdf', 'zoning_document', 'site_plan', 'elevation', 'other'));
                END IF;
            END
            $$;
            """
        ]
        
        # Execute each statement separately
        for statement in create_statements:
            await self.db_manager.execute(statement)
        
        # Execute migration statements
        self.logger.info("Running database migrations...")
        for statement in migration_statements:
            await self.db_manager.execute(statement)
        
        self.logger.info("Database tables created successfully")
    
    async def _insert_initial_data(self) -> None:
        """Insert initial development data."""
        self.logger.info("Inserting initial data...")
        
        # Insert sample agent metrics (one by one to avoid conflicts)
        agent_ids = [
            'A1-Zoning', 'A2-SiteLayout', 'A3-FloorPlans', 'A4-Openings',
            'A5-Kitchen', 'A6-Baths', 'A7-Stairs', 'A8-MEP',
            'A9-Structure', 'A10-Elevations', 'A11-QA', 'A12-Sheets'
        ]
        
        for agent_id in agent_ids:
            insert_sql = """
            INSERT INTO agent_metrics (agent_id, request_count, success_count, failure_count, avg_processing_time)
            VALUES (:agent_id, :request_count, :success_count, :failure_count, :avg_processing_time)
            """
            await self.db_manager.execute(insert_sql, {
                'agent_id': agent_id,
                'request_count': 0,
                'success_count': 0,
                'failure_count': 0,
                'avg_processing_time': 0
            })
        self.logger.info("Initial data inserted successfully")
    
    async def create_sample_project(self) -> None:
        """Create a sample project for testing."""
        self.logger.info("Creating sample project...")
        
        sample_project_sql = """
        INSERT INTO projects (name, address, municipality, status)
        VALUES (
            'Sample Residential Project',
            '123 Main Street, Anytown, USA',
            'Anytown Planning Department',
            'draft'
        )
        RETURNING id;
        """
        
        result = await self.db_manager.fetch_one(sample_project_sql)
        project_id = result['id']
        
        self.logger.info(f"Sample project created with ID: {project_id}")
        return project_id
    
    async def verify_setup(self) -> None:
        """Verify that the setup was successful."""
        self.logger.info("Verifying setup...")
        
        # Check database connection
        try:
            result = await self.db_manager.fetch_one("SELECT 1 as test")
            assert result['test'] == 1
            self.logger.info("✓ Database connection verified")
        except Exception as e:
            self.logger.error(f"✗ Database connection failed: {e}")
            raise
        
        # Check tables exist
        tables_query = """
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public' 
        AND table_name IN ('projects', 'artifacts', 'workflow_states', 'agent_metrics', 'project_documents');
        """
        
        tables = await self.db_manager.fetch_all(tables_query)
        expected_tables = {'projects', 'artifacts', 'workflow_states', 'agent_metrics', 'project_documents'}
        found_tables = {row['table_name'] for row in tables}
        
        if expected_tables.issubset(found_tables):
            self.logger.info("✓ All required tables exist")
        else:
            missing = expected_tables - found_tables
            self.logger.error(f"✗ Missing tables: {missing}")
            raise Exception("Missing required tables")
        
        # Check agent metrics
        metrics_query = "SELECT COUNT(*) as count FROM agent_metrics"
        result = await self.db_manager.fetch_one(metrics_query)
        
        if result['count'] == 12:
            self.logger.info("✓ All agent metrics initialized")
        else:
            self.logger.warning(f"⚠ Expected 12 agent metrics, found {result['count']}")
        
        self.logger.info("Setup verification completed successfully")
    
    async def cleanup(self) -> None:
        """Clean up resources."""
        if self.db_manager:
            await self.db_manager.disconnect()
    
    async def run_full_setup(self) -> None:
        """Run the complete development setup."""
        try:
            self.logger.info("Starting SmartPrints development setup...")
            
            # Set up database
            await self.setup_database()
            
            # Create sample project
            await self.create_sample_project()
            
            # Verify setup
            await self.verify_setup()
            
            self.logger.info("🎉 SmartPrints development setup completed successfully!")
            self.logger.info("You can now run 'make up' to start all services")
            
        except Exception as e:
            self.logger.error(f"Setup failed: {e}")
            raise
        finally:
            await self.cleanup()


async def main():
    """Main setup function."""
    # Set up logging
    setup_logging("smartprints-dev-setup")
    
    # Run setup
    setup = DevelopmentSetup()
    await setup.run_full_setup()


if __name__ == "__main__":
    asyncio.run(main())
