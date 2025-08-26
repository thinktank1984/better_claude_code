#!/usr/bin/env python3
"""
Test form extraction with DSPy using gpt-4o model via LiteLLM
"""

import dspy
import json

# Configure DSPy with LiteLLM proxy using gpt-4o model
lm = dspy.LM(
    model="openai/gpt-4o",
    api_base="http://localhost:4000/v1",
    api_key="sk-1234567890abcdef",
    temperature=0.1
)

dspy.configure(lm=lm)

print("✓ DSPy configured with LiteLLM proxy")
print(f"  Model: openai/gpt-4o")
print(f"  Base URL: http://localhost:4000/v1")
print(f"  Temperature: 0.1")

# Define DSPy signature for form extraction
class FormExtractionSignature(dspy.Signature):
    """Extract structured information from Microsoft Access form definitions."""
    form_content = dspy.InputField(desc="Raw form content from Access export")
    form_name = dspy.OutputField(desc="Name of the form")
    form_type = dspy.OutputField(desc="Type of form (dialog, continuous, single, etc.)")
    controls = dspy.OutputField(desc="JSON array of form controls with properties")
    record_source = dspy.OutputField(desc="Data source (table/query) for the form")
    properties = dspy.OutputField(desc="Form-level properties as JSON object")

# Create ChainOfThought module
form_extractor = dspy.ChainOfThought(FormExtractionSignature)

# Load form content
with open('../pipeline_output/generated_forms/forms_extract/CustomerDetails_extracted.txt', 'r') as f:
    form_content = f.read()

print(f"\nForm content length: {len(form_content)} characters")
print("Testing DSPy form extraction with gpt-4o...")

try:
    # Execute extraction
    result = form_extractor(form_content=form_content)
    
    print("\n✓ Extraction completed successfully!")
    print(f"Form name: {result.form_name}")
    print(f"Form type: {result.form_type}")
    print(f"Record source: {result.record_source}")
    
    # Parse JSON fields safely
    try:
        controls = json.loads(result.controls) if result.controls else []
        print(f"Controls count: {len(controls)}")
        if controls:
            print(f"First control: {controls[0]}")
    except json.JSONDecodeError:
        print(f"Controls (raw): {result.controls[:200]}...")
    
    try:
        properties = json.loads(result.properties) if result.properties else {}
        print(f"Properties count: {len(properties)}")
    except json.JSONDecodeError:
        print(f"Properties (raw): {result.properties[:200]}...")
        
    print(f"\nFull result structure:")
    print(f"- form_name: {result.form_name}")
    print(f"- form_type: {result.form_type}")
    print(f"- record_source: {result.record_source}")
    print(f"- controls length: {len(result.controls) if result.controls else 0}")
    print(f"- properties length: {len(result.properties) if result.properties else 0}")
    
except Exception as e:
    print(f"❌ Error during extraction: {e}")
    import traceback
    traceback.print_exc()