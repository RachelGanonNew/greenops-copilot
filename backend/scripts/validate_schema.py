"""
Database schema validation script for GreenOps Copilot.

This script validates the database schema by:
1. Checking all models are properly defined
2. Verifying relationships between models
3. Validating constraints and indexes
4. Checking for missing or incorrect column types
"""
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple, Type, Any
from inspect import getmembers, isclass

# Add the parent directory to the path so we can import app
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import inspect, Table, Column, ForeignKey, Index
from sqlalchemy.orm import RelationshipProperty
from sqlalchemy.orm.decl_api import DeclarativeMeta

from app.db.database import Base, engine
from app.models import (
    User, Repository, RepositoryAnalysis, Optimization,
    Workflow, WorkflowRun, WorkflowAnalysis,
    GitHubInstallation, GitHubRepository,
    SlackInstallation, SlackMessage
)

class SchemaValidator:
    """Validates the database schema against the SQLAlchemy models."""
    
    def __init__(self):
        self.issues: List[str] = []
        self.validated_models: Set[Type[Base]] = set()
        self.validated_tables: Set[str] = set()
        self.foreign_key_constraints: Dict[str, List[Tuple[str, str]]] = {}
        self.indexes: Dict[str, List[Index]] = {}
    
    def validate_all(self) -> bool:
        """Validate all models in the application."""
        print("🔍 Validating database schema...\n")
        
        # Get all SQLAlchemy models
        models = self._get_all_models()
        
        # First pass: validate each model individually
        for model in models:
            self._validate_model(model)
        
        # Second pass: validate relationships between models
        for model in models:
            self._validate_relationships(model)
        
        # Third pass: validate database schema against models
        self._validate_schema()
        
        # Print summary
        if not self.issues:
            print("\n✅ No issues found in the database schema!")
            return True
        else:
            print(f"\n❌ Found {len(self.issues)} issue(s):\n")
            for i, issue in enumerate(self.issues, 1):
                print(f"{i}. {issue}")
            return False
    
    def _get_all_models(self) -> List[Type[Base]]:
        """Get all SQLAlchemy models in the application."""
        # Import all model modules to ensure they're registered with SQLAlchemy
        from app.models import (
            base, user, repository, workflow, github, slack
        )
        
        # Get all classes that inherit from Base
        models: List[Type[Base]] = []
        
        # Get all attributes from the models module
        for module in [user, repository, workflow, github, slack]:
            for name, obj in getmembers(module, isclass):
                if (
                    isinstance(obj, DeclarativeMeta) and 
                    issubclass(obj, Base) and 
                    obj != Base and 
                    not obj.__module__.startswith('sqlalchemy')
                ):
                    models.append(obj)
        
        return models
    
    def _validate_model(self, model: Type[Base]) -> None:
        """Validate a single SQLAlchemy model."""
        if model in self.validated_models:
            return
        
        self.validated_models.add(model)
        table_name = model.__tablename__
        
        print(f"Validating model: {model.__name__} ({table_name})")
        
        # Check if table exists in the database
        if not inspect(engine).has_table(table_name):
            self.issues.append(f"Table '{table_name}' does not exist in the database")
            return
        
        # Get database table and model columns
        db_table = Table(table_name, Base.metadata, autoload_with=engine)
        model_columns = {c.name: c for c in model.__table__.columns}
        
        # Store indexes for later validation
        self.indexes[table_name] = model.__table__.indexes
        
        # Store foreign key constraints for later validation
        self.foreign_key_constraints[table_name] = []
        for fk in model.__table__.foreign_key_constraints:
            for col in fk.columns:
                self.foreign_key_constraints[table_name].append((col.name, fk.referred_table))
        
        # Check columns in the database against the model
        for db_col in db_table.columns:
            if db_col.name not in model_columns:
                self.issues.append(
                    f"Column '{db_col.name}' exists in database table '{table_name}' "
                    f"but not in model {model.__name__}"
                )
                continue
            
            model_col = model_columns[db_col.name]
            
            # Check column types
            if str(db_col.type) != str(model_col.type):
                self.issues.append(
                    f"Type mismatch for column '{table_name}.{db_col.name}': "
                    f"database has {db_col.type}, model has {model_col.type}"
                )
            
            # Check nullable
            if db_col.nullable != model_col.nullable:
                self.issues.append(
                    f"Nullable mismatch for column '{table_name}.{db_col.name}': "
                    f"database has {db_col.nullable}, model has {model_col.nullable}"
                )
            
            # Check default values
            if db_col.default != model_col.default:
                self.issues.append(
                    f"Default value mismatch for column '{table_name}.{db_col.name}'"
                )
    
    def _validate_relationships(self, model: Type[Base]) -> None:
        """Validate relationships between models."""
        table_name = model.__tablename__
        
        # Get all relationships in the model
        relationships = {
            name: prop 
            for name, prop in model.__mapper__.relationships.items()
            if isinstance(prop, RelationshipProperty)
        }
        
        for rel_name, rel in relationships.items():
            # Skip if this is a viewonly relationship
            if rel.viewonly:
                continue
                
            # Get the target model and table
            target_model = rel.mapper.class_
            target_table = target_model.__tablename__
            
            # Check if the target model has been validated
            if target_model not in self.validated_models:
                self.issues.append(
                    f"Relationship '{model.__name__}.{rel_name}' references "
                    f"unvalidated model '{target_model.__name__}'"
                )
                continue
            
            # Check if the relationship is properly defined
            if not rel.back_populates and not rel.backref:
                self.issues.append(
                    f"Relationship '{model.__name__}.{rel_name}' is missing back_populates "
                    "or backref"
                )
            
            # Check foreign key constraints
            fk_columns = [col.name for col in rel.local_columns]
            fk_found = False
            
            for fk_col, fk_table in self.foreign_key_constraints.get(table_name, []):
                if fk_table == target_table and fk_col in fk_columns:
                    fk_found = True
                    break
            
            if not fk_found:
                self.issues.append(
                    f"Missing foreign key constraint for relationship "
                    f"'{model.__name__}.{rel_name}'"
                )
    
    def _validate_schema(self) -> None:
        """Validate the database schema against the models."""
        inspector = inspect(engine)
        
        # Check for missing tables in the database
        for model in self.validated_models:
            table_name = model.__tablename__
            if not inspector.has_table(table_name):
                self.issues.append(
                    f"Table '{table_name}' is defined in models but does not exist in the database"
                )
        
        # Check for missing indexes
        for table_name, indexes in self.indexes.items():
            if not inspector.has_table(table_name):
                continue
                
            db_indexes = {
                idx['name']: idx for idx in 
                inspector.get_indexes(table_name)
            }
            
            for idx in indexes:
                if idx.name not in db_indexes:
                    self.issues.append(
                        f"Index '{idx.name}' is defined in model but does not exist "
                        f"in database table '{table_name}'"
                    )
                else:
                    # Check index columns
                    db_idx = db_indexes[idx.name]
                    model_columns = {c.name for c in idx.columns}
                    db_columns = set(db_idx['column_names'])
                    
                    if model_columns != db_columns:
                        self.issues.append(
                            f"Index '{idx.name}' on table '{table_name}' has different columns "
                            f"in model ({model_columns}) vs database ({db_columns})"
                        )
        
        # Check for extra tables in the database
        db_tables = set(inspector.get_table_names())
        model_tables = {m.__tablename__ for m in self.validated_models}
        
        # Filter out known system tables
        system_tables = {'alembic_version', 'spatial_ref_sys'}
        extra_tables = db_tables - model_tables - system_tables
        
        for table in extra_tables:
            self.issues.append(
                f"Table '{table}' exists in the database but is not defined in any model"
            )

def main() -> int:
    """Main entry point for the schema validation script."""
    try:
        validator = SchemaValidator()
        success = validator.validate_all()
        return 0 if success else 1
    except Exception as e:
        print(f"\n❌ Error validating schema: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
