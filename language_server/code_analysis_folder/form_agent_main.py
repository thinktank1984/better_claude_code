#!/usr/bin/env python3
"""
Form Agent Main Entry Point
============================

Main orchestration tool for form migration with step-based processing.
Combines all pipeline steps into a cohesive workflow with CLI interface.
"""
"""
TODO: update status for each item
    Add RAG/Templates
        per ui element/column type
    intsall windows
        clone repo
        
    create db locally
    test full pipeline after DSPy
    add extractlib after fix for relations
    large files
    sample access file
        extract code
        convert to sql server
    add liquidbase to database refactoring
    add prj mgm tool and github issues
    Step 7:
        Loop:
            add referecned queries definition to form json
              with mapping to to refactored tables
            map Acess-queries to refactored linq queries using Models
    Loop:
        map fields in froms to:
        Mudbazor using RAG
        Model/linq query
        add to FJ
    Loop
        get all macros used by form
        map depedency of macros to tables/queries
        convert to Models/linq
        convert to csharp
    Loop
        get all vba used by form
        map depedency of macros to tables/queries
        convert to Models/linq
        convert to csharp
    Convert FORM to csharp razor
    build/fix
    Add featutre 1 to 10
        build/fix

"""

import argparse
import json
import textwrap
from pathlib import Path
from typing import Dict, Any, Optional

# Import all step modules
from form_migration.config import FormMigrationConfig
from form_migration.step0_refactor_agent import Step0RefactorAgent
from form_migration.step1_utf8_conversion import Step1Utf8Conversion
from form_migration.step2_extract_elements import Step2ExtractElements
from form_migration.step3_generate_json import Step3GenerateJson
from form_migration.extractors import DSPyFormExtractor
from form_migration.utils import FormMigrationUtils


class FormMigrationTool:
    """Main form migration tool orchestrating all pipeline steps."""
    
    def __init__(self, output_dir: Optional[str] = None, config: Optional[FormMigrationConfig] = None):
        """Initialize the form migration tool.
        
        Args:
            output_dir: Optional output directory override
            config: Optional configuration object
        """
        self.config = config or FormMigrationConfig()
        if output_dir:
            self.config.output_dir = Path(output_dir)
        
        # Ensure output directory exists
        self.config.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize step processors
        self.step0_refactor = Step0RefactorAgent(self.config)
        self.step1_utf8 = Step1Utf8Conversion(self.config)
        self.step2_extract = Step2ExtractElements(self.config)
        self.utils = FormMigrationUtils(self.config)
        self.extractors = DSPyFormExtractor(self.config)
        self.step3_json = Step3GenerateJson(self.config, self.utils, self.extractors)
    
    def convert_form_to_json_with_status(self, form_name: str, original_file_path: str, 
                                       skip_utf8: bool = False, skip_extract: bool = False, 
                                       skip_refactor: bool = False, connection_key: str = "db_3", 
                                       target_schema_file: str = None, 
                                       use_dspy: bool = True, skip_linq_conversion: bool = False) -> Dict[str, Any]:
        """Convert form file to JSON format with status tracking and file pipeline.
        
        Args:
            form_name: Name of the form to process
            original_file_path: Path to the original form file
            skip_utf8: Whether to skip UTF-8 conversion
            skip_extract: Whether to skip element extraction
            skip_refactor: Whether to skip refactor agent
            connection_key: Database connection key for refactor agent
            target_schema_file: Target schema file for refactor agent
            use_dspy: Whether to use DSPy for AI extraction
            
        Returns:
            Dictionary containing processing results and file pipeline
        """
        print(f"\n=== Processing form: {form_name} ===")
        
        # Step 0: Refactor agent (prerequisite analysis)
        refactor_success, refactor_analysis_path = self.step0_refactor.run_prerequisite_refactor_agent(
            form_name, skip_refactor, connection_key, target_schema_file
        )
        
        if not refactor_success:
            return {
                "error": "Refactor agent analysis failed",
                "form_name": form_name,
                "status_tracking": self.step0_refactor._get_form_status(form_name)
            }
        
        # Step 1: UTF-8 conversion
        input_folder = str(Path(original_file_path).parent)
        utf8_success, utf8_file_path = self.step1_utf8.run_prerequisite_utf8_conversion(
            input_folder, form_name, skip_utf8
        )
        
        if not utf8_success:
            return {
                "error": "UTF-8 conversion failed",
                "form_name": form_name,
                "status_tracking": self.step1_utf8._get_form_status(form_name),
                "file_pipeline": {
                    "refactor_analysis_file": refactor_analysis_path
                }
            }
        
        # Step 2: Extract important elements
        extract_success, extracted_file_path = self.step2_extract.run_prerequisite_extract_elements(
            utf8_file_path, form_name, skip_extract
        )
        
        if not extract_success:
            return {
                "error": "Element extraction failed", 
                "form_name": form_name,
                "status_tracking": self.step2_extract._get_form_status(form_name),
                "file_pipeline": {
                    "refactor_analysis_file": refactor_analysis_path,
                    "original_file": original_file_path,
                    "utf8_file": utf8_file_path
                }
            }
        
        # Step 3: Generate JSON
        json_success, json_output_path, result = self.step3_json.run_step3_generate_json(
            extracted_file_path, form_name, use_dspy
        )
        
        if not json_success:
            return result  # Error result already formatted by step3
        
        # Add complete file pipeline to result
        result["file_pipeline"] = {
            "refactor_analysis_file": refactor_analysis_path,
            "original_file": original_file_path,
            "utf8_file": utf8_file_path,
            "extracted_file": extracted_file_path,
            "json_file": json_output_path
        }
        
        return result
    
    def save_json_result(self, form_name: str, result: Dict[str, Any], original_file_path: str) -> Path:
        """Save extraction result to JSON file using mirrored directory structure.
        
        Args:
            form_name: Name of the form
            result: Extraction result dictionary
            original_file_path: Original file path for mirroring
            
        Returns:
            Path to the saved JSON file
        """
        return self.utils.save_json_result(form_name, result, original_file_path, self.config.output_dir)
    
    # Delegation methods for backward compatibility with tests
    def run_prerequisite_utf8_conversion(self, input_folder: str, form_name: str, skip_utf8: bool = False):
        """Delegate to step1_utf8 processor."""
        return self.step1_utf8.run_prerequisite_utf8_conversion(input_folder, form_name, skip_utf8)
    
    def run_prerequisite_extract_elements(self, input_file: str, form_name: str, skip_extract: bool = False):
        """Delegate to step2_extract processor."""
        return self.step2_extract.run_prerequisite_extract_elements(input_file, form_name, skip_extract)
    
    def run_prerequisite_table_mapping(self, json_file: str, form_name: str, **kwargs):
        """Delegate to utils processor."""
        return self.utils.run_prerequisite_table_mapping(json_file, form_name, **kwargs)
    
    def run_prerequisite_table_enhancement(self, json_file: str, form_name: str, **kwargs):
        """Delegate to utils processor.""" 
        return self.utils.run_prerequisite_table_enhancement(json_file, form_name, **kwargs)
    
    def run_prerequisite_linq_conversion(self, json_file: str, form_name: str, skip_linq_conversion: bool = False):
        """Delegate to utils processor."""
        return self.utils.run_prerequisite_linq_conversion(json_file, form_name, skip_linq_conversion)
    
    def extract_record_sources(self, form_content: str):
        """Delegate to utils processor."""
        return self.utils.extract_record_sources(form_content)
    
    def extract_vba_code(self, vba_content: str):
        """Delegate to utils processor."""
        return self.utils.extract_vba_code(vba_content)
    
    def is_valid_record_source(self, source_name: str) -> bool:
        """Delegate to utils processor."""
        return self.utils.is_valid_record_source(source_name)
    
    def load_form_file(self, file_path: str) -> str:
        """Delegate to utils processor."""
        return self.utils.load_form_file(file_path)
    
    def get_form_status(self, form_name: str):
        """Delegate to utils processor (status tracking)."""
        return self.utils._get_form_status(form_name)
    
    def update_form_status(self, form_name: str, step: str, status: str):
        """Delegate to utils processor (status tracking)."""
        return self.utils._update_form_status(form_name, step, status)
    
    def get_step_output_path(self, input_file: str, step: str):
        """Delegate to utils processor."""
        return self.utils.get_step_output_path(input_file, step)
    
    def find_query_file(self, query_name: str, form_file: str):
        """Delegate to utils processor."""
        return self.utils.find_query_file(query_name, form_file)
    
    def get_table_mappings_file_path(self, form_file: str):
        """Delegate to utils processor."""
        return self.utils.get_table_mappings_file_path(form_file)
    
    # Legacy attributes for backward compatibility
    @property
    def dspy_extractor(self):
        """Backward compatibility alias for extractors."""
        return self.extractors
    
    @property
    def langextract_extractor(self):
        """Backward compatibility - return None since we use DSPy only."""
        return None
    
    @property
    def step_names(self):
        """Backward compatibility - return step configuration."""
        return self.config.pipeline_steps
    
    def run_prerequisite_linq_conversion(self, json_file: str, form_name: str, skip_linq_conversion: bool = False):
        """Delegate to utils processor."""
        return self.utils.run_prerequisite_linq_conversion(json_file, form_name, skip_linq_conversion)
    
    def find_query_file(self, query_name: str, form_file: str):
        """Delegate to utils processor."""
        return self.utils.find_query_file(query_name, form_file)
    
    def get_table_mappings_file_path(self, form_file: str):
        """Delegate to utils processor."""
        return self.utils.get_table_mappings_file_path(form_file)


def demonstrate_dspy_usage():
    """Sample code demonstrating DSPy usage."""
    print("\n" + "="*60)
    print("DSPy SAMPLE CODE DEMONSTRATION")
    print("="*60)
    
    try:
        import os
        import dspy
        
        # Basic DSPy setup - try multiple Gemini models
        gemini_models = [
            'gemini/gemini-2.5-pro',
            'gemini-2.5-flash-direct', 
            'gemini/gemini-1.5-flash'
        ]
        
        # Use the first available model
        api_key = os.getenv('GEMINI_API_KEY')
        model_to_use = gemini_models[0]  # Default to 2.5-pro
        
        lm = dspy.LM(model_to_use, api_key=api_key)
        dspy.configure(lm=lm)
        
        print(f"Using model: {model_to_use}")
        
        # Define a simple signature
        class QuestionAnswer(dspy.Signature):
            """Answer questions about Microsoft Access forms."""
            question = dspy.InputField()
            answer = dspy.OutputField()
        
        # Create a ChainOfThought module
        qa_module = dspy.ChainOfThought(QuestionAnswer)
        
        # Example usage
        response = qa_module(question="What are the main components of an Access form?")
        print(f"Question: What are the main components of an Access form?")
        print(f"Answer: {response.answer}")
        
        print(" DSPy demonstration completed successfully!")
        
    except Exception as e:
        print(f"L DSPy demonstration failed: {e}")


def main():
    """Main entry point for the form migration tool."""
    parser = argparse.ArgumentParser(
        description="Convert Microsoft Access forms to JSON using AI extraction",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""
        Examples:
          %(prog)s --demo                    # Run demonstrations
          %(prog)s --list-models             # List available model configurations
          %(prog)s form.txt                  # Convert single form file (skips refactor analysis by default)
          %(prog)s --model gpt4o_agent form.txt  # Use specific model from config
          %(prog)s --output-dir ./output form.txt  # Custom output directory
          %(prog)s --no-skip-refactor form.txt  # Enable refactor agent analysis step (step0)
          %(prog)s --connection-key db_1 --no-skip-refactor form.txt  # Use different database connection for refactor agent
          %(prog)s --target-schema-file /path/to/schema.sql --no-skip-refactor form.txt  # Custom target schema for analysis
          %(prog)s --form-config ./custom_form_config.json form.txt  # Custom form config
          %(prog)s --dspy-only form.txt      # Use only DSPy extraction
        """)
    )
    
    parser.add_argument('form_file', nargs='?', help='Path to form file (.txt)')
    parser.add_argument('--output-dir', default='../pipeline_output/generated_forms',
                       help='Output directory for JSON files')
    parser.add_argument('--config', default=None,
                       help='Path to central configuration file (default: auto-detect from project root)')
    parser.add_argument('--model', default='gemini_2_5_flash',
                       help='Model configuration key from central config (default: gemini_2_5_flash)')
    parser.add_argument('--demo', action='store_true', 
                       help='Run sample code demonstrations')
    parser.add_argument('--dspy-only', action='store_true',
                       help='Use only DSPy extraction')
    parser.add_argument('--list-models', action='store_true',
                       help='List available model configurations from central config')
    parser.add_argument('--skip-utf8', action='store_true',
                       help='Skip UTF-8 conversion step')
    parser.add_argument('--skip-extract', action='store_true', 
                       help='Skip element extraction step')
    parser.add_argument('--skip-refactor', action='store_true', default=True,
                       help='Skip refactor agent analysis step (step0) - default: True')
    parser.add_argument('--no-skip-refactor', action='store_true',
                       help='Enable refactor agent analysis step (overrides --skip-refactor)')
    parser.add_argument('--connection-key', type=str, default='db_3',
                       help='Database connection key for refactor agent (default: db_3)')
    parser.add_argument('--target-schema-file', type=str,
                       help='Target schema file for refactor agent analysis')
    parser.add_argument('--form-config', type=str,
                       help='Path to form migration configuration JSON file')
    
    args = parser.parse_args()
    
    print("🔧 Form Migration Tool - DSPy + Central Config")
    print("="*60)
    
    # Initialize configuration
    try:
        config = FormMigrationConfig(args.config, args.form_config)
    except Exception as e:
        print(f"❌ Failed to load configuration: {e}")
        return 1
    
    # List available models
    if args.list_models:
        print("\n📋 Available Model Configurations:")
        print("-" * 40)
        for model_key, model_config in config.model_configs.items():
            provider = model_config.get('provider', 'unknown')
            model_name = model_config.get('config', {}).get('model', 'unknown')
            base_url = model_config.get('config', {}).get('base_url', 'N/A')
            print(f"  {model_key}:")
            print(f"    Provider: {provider}")
            print(f"    Model: {model_name}")
            print(f"    Base URL: {base_url}")
            print()
        return 0
    
    # Run demonstrations
    if args.demo:
        demonstrate_dspy_usage()
        return 0
    
    # Validate form file argument
    if not args.form_file:
        print("L Error: Form file is required (use --demo to see examples)")
        parser.print_help()
        return
    
    try:
        # Update configuration to use selected model
        if args.model != config.default_model_key:
            print(f"🔄 Switching to model: {args.model}")
            config.default_model_key = args.model
            config.default_model_config = config.model_configs.get(args.model, {})
            
            # Update model settings
            model_config_data = config.default_model_config.get('config', {})
            config.default_model = model_config_data.get('model', 'gemini-2.5-flash-direct')
            config.litellm_base_url = model_config_data.get('base_url', 'http://localhost:4000/v1')
            config.api_key_vault_ref = model_config_data.get('api_key', 'VAULT:GOOGLE-API-KEY')
            config.gemini_api_key = config._extract_api_key(config.api_key_vault_ref)
            
            print(f"✓ Using model: {config.default_model}")
        
        # Initialize migration tool with the updated config
        migration_tool = FormMigrationTool(args.output_dir, config)
        
        # Use DSPy-only approach
        use_dspy = True
        
        # Handle --no-skip-refactor override
        skip_refactor = args.skip_refactor
        if args.no_skip_refactor:
            skip_refactor = False
        
        # Extract form name from file path
        form_name = Path(args.form_file).stem
        
        # Convert form to JSON using the new method with skip parameters
        result = migration_tool.convert_form_to_json_with_status(
            form_name=form_name,
            original_file_path=args.form_file,
            skip_utf8=args.skip_utf8,
            skip_extract=args.skip_extract,
            skip_refactor=skip_refactor,
            connection_key=args.connection_key,
            target_schema_file=args.target_schema_file,
            use_dspy=use_dspy
        )
        
        # Save result
        output_file = migration_tool.save_json_result(form_name, result, args.form_file)
        
        print(f"\n Form migration completed successfully!")
        print(f"=� Output saved to: {output_file}")
        
        # Print summary
        if result.get("record_sources"):
            record_sources_list = result["record_sources"]
            if record_sources_list and isinstance(record_sources_list[0], dict):
                # New structured format
                source_names = [src["name"] for src in record_sources_list]
                print(f"=� Record sources found: {', '.join(source_names)}")
                for src in record_sources_list:
                    print(f"   - {src['name']} ({src['source_type']}) from {src['source_origin']}")
            else:
                # Legacy format (list of strings)
                print(f"=� Record sources found: {', '.join(record_sources_list)}")
        
    except Exception as e:
        print(f"\nL Migration failed: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())