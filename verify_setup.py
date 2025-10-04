"""Verification script to check project setup."""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment
load_dotenv()


def check_mark(condition):
    """Return check mark or X based on condition."""
    return "✅" if condition else "❌"


def verify_environment():
    """Verify environment variables."""
    print("\n🔐 Environment Variables:")
    
    required_vars = {
        'OPENAI_API_KEY': 'Required for LLM operations',
        'LANGSMITH_API_KEY': 'Required for tracing',
    }
    
    optional_vars = {
        'OPENWEATHER_API_KEY': 'Optional for weather features',
        'LANGSMITH_PROJECT': 'Optional (defaults to ai-engineer-assignment)'
    }
    
    all_valid = True
    
    for var, desc in required_vars.items():
        value = os.getenv(var)
        is_valid = value and len(value) > 10 and not value.startswith('your_')
        print(f"  {check_mark(is_valid)} {var}: {desc}")
        if not is_valid:
            all_valid = False
    
    for var, desc in optional_vars.items():
        value = os.getenv(var)
        is_set = value and len(value) > 0
        print(f"  {check_mark(is_set)} {var}: {desc}")
    
    return all_valid


def verify_dependencies():
    """Verify required packages are installed."""
    print("\n📦 Dependencies:")
    
    required_packages = [
        'langchain',
        'langgraph',
        'langsmith',
        'openai',
        'qdrant_client',
        'streamlit',
        'pypdf2',
        'requests',
        'pytest'
    ]
    
    all_installed = True
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - NOT INSTALLED")
            all_installed = False
    
    return all_installed


def verify_project_structure():
    """Verify project structure."""
    print("\n📁 Project Structure:")
    
    required_paths = [
        'src/agents/',
        'src/graph/',
        'src/vector_store/',
        'src/utils/',
        'src/evaluation/',
        'tests/',
        'config/config.yaml',
        'app.py',
        'requirements.txt',
        'README.md'
    ]
    
    all_exist = True
    
    for path in required_paths:
        full_path = Path(path)
        exists = full_path.exists()
        print(f"  {check_mark(exists)} {path}")
        if not exists:
            all_exist = False
    
    return all_exist


def verify_imports():
    """Verify core imports work."""
    print("\n🔧 Core Imports:")
    
    imports_to_test = [
        ('src.agents.decision_agent', 'DecisionAgent'),
        ('src.agents.weather_agent', 'WeatherAgent'),
        ('src.agents.rag_agent', 'RAGAgent'),
        ('src.vector_store.qdrant_client', 'QdrantVectorStore'),
        ('src.vector_store.embeddings', 'EmbeddingGenerator'),
        ('src.graph.workflow', 'create_workflow'),
        ('src.utils.pdf_processor', 'PDFProcessor'),
        ('src.utils.validators', 'InputValidator'),
    ]
    
    all_imported = True
    
    sys.path.insert(0, str(Path(__file__).parent))
    
    for module_name, class_name in imports_to_test:
        try:
            module = __import__(module_name, fromlist=[class_name])
            getattr(module, class_name)
            print(f"  ✅ {module_name}.{class_name}")
        except Exception as e:
            print(f"  ❌ {module_name}.{class_name} - {e}")
            all_imported = False
    
    return all_imported


def main():
    """Run all verification checks."""
    print("=" * 60)
    print("  AI Engineer Assignment - Setup Verification")
    print("=" * 60)
    
    checks = [
        ("Environment Variables", verify_environment),
        ("Dependencies", verify_dependencies),
        ("Project Structure", verify_project_structure),
        ("Core Imports", verify_imports)
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Error during {name} check: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("  Summary")
    print("=" * 60)
    
    all_passed = all(result for _, result in results)
    
    for name, result in results:
        status = "PASS" if result else "FAIL"
        symbol = "✅" if result else "❌"
        print(f"  {symbol} {name}: {status}")
    
    print("\n" + "=" * 60)
    
    if all_passed:
        print("\n🎉 All checks passed! Your setup is ready.")
        print("\nNext steps:")
        print("  1. Run demo: python demo.py")
        print("  2. Run tests: pytest")
        print("  3. Start app: streamlit run app.py")
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  - Install dependencies: pip install -r requirements.txt")
        print("  - Set up .env file: cp .env.example .env")
        print("  - Add your API keys to .env")
    
    print()
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
