#!/usr/bin/env python3
"""
Script per eseguire tutti i test del progetto Autismo
"""
import os
import sys
import subprocess
import argparse
from pathlib import Path


def run_python_tests(args):
    """Esegue i test Python con pytest"""
    print("🐍 Esecuzione test Python...")
    
    cmd = ["python3", "-m", "pytest"]
    
    if args.verbose:
        cmd.append("-v")
    
    if args.coverage:
        cmd.extend(["--cov=backend", "--cov=app"])
    
    if args.html_coverage:
        cmd.append("--cov-report=html")
    
    if args.markers:
        cmd.extend(["-m", args.markers])
    
    if args.test_file:
        cmd.append(args.test_file)
    else:
        cmd.append("tests/")
    
    try:
        result = subprocess.run(cmd, check=True)
        print("✅ Test Python completati con successo!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Test Python falliti: {e}")
        return False


def run_frontend_tests(args):
    """Esegue i test frontend con Jest"""
    print("🌐 Esecuzione test Frontend...")
    
    frontend_test_dir = Path("tests/frontend")
    if not frontend_test_dir.exists():
        print("⚠️  Directory test frontend non trovata")
        return True
    
    # Verifica se Node.js è installato
    try:
        subprocess.run(["node", "--version"], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠️  Node.js non trovato, saltando test frontend")
        return True
    
    # Cambia directory
    original_dir = os.getcwd()
    os.chdir(frontend_test_dir)
    
    try:
        # Installa dipendenze se necessario
        if not Path("node_modules").exists():
            print("📦 Installazione dipendenze npm...")
            subprocess.run(["npm", "install"], check=True)
        
        # Esegui i test
        cmd = ["npm", "test"]
        if args.coverage:
            cmd = ["npm", "run", "test:coverage"]
        
        result = subprocess.run(cmd, check=True)
        print("✅ Test Frontend completati con successo!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Test Frontend falliti: {e}")
        return False
    except FileNotFoundError:
        print("⚠️  npm non trovato, saltando test frontend")
        return True
    finally:
        os.chdir(original_dir)


def run_integration_tests(args):
    """Esegue i test di integrazione"""
    print("🔗 Esecuzione test di integrazione...")
    
    cmd = ["python3", "-m", "pytest", "-m", "integration"]
    
    if args.verbose:
        cmd.append("-v")
    
    try:
        result = subprocess.run(cmd, check=True)
        print("✅ Test di integrazione completati!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Test di integrazione falliti: {e}")
        return False


def generate_coverage_report():
    """Genera report di coverage combinato"""
    print("📊 Generazione report coverage...")
    
    try:
        # Report HTML
        subprocess.run(["python3", "-m", "coverage", "html"], check=True)
        print("✅ Report HTML generato in htmlcov/")
        
        # Report terminale
        subprocess.run(["python3", "-m", "coverage", "report"], check=True)
        
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Errore generazione report: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Esegue i test per il progetto Autismo")
    
    parser.add_argument("--python-only", action="store_true", 
                       help="Esegue solo i test Python")
    parser.add_argument("--frontend-only", action="store_true", 
                       help="Esegue solo i test Frontend")
    parser.add_argument("--integration-only", action="store_true", 
                       help="Esegue solo i test di integrazione")
    parser.add_argument("--no-coverage", dest="coverage", action="store_false", 
                       help="Disabilita il coverage")
    parser.add_argument("--html-coverage", action="store_true", 
                       help="Genera report HTML coverage")
    parser.add_argument("-v", "--verbose", action="store_true", 
                       help="Output verboso")
    parser.add_argument("-m", "--markers", 
                       help="Esegue solo test con markers specifici")
    parser.add_argument("--test-file", 
                       help="Esegue un file di test specifico")
    parser.add_argument("--fast", action="store_true", 
                       help="Esegue solo test veloci")
    
    args = parser.parse_args()
    
    if args.fast:
        args.markers = "not slow"
    
    print("🧪 Avvio suite di test Autismo Screening Tool")
    print("=" * 50)
    
    success = True
    
    # Determina quali test eseguire
    run_python = not (args.frontend_only or args.integration_only)
    run_frontend = not (args.python_only or args.integration_only)
    run_integration = args.integration_only or not (args.python_only or args.frontend_only)
    
    if args.python_only:
        run_python = True
        run_frontend = False
        run_integration = False
    elif args.frontend_only:
        run_python = False
        run_frontend = True
        run_integration = False
    
    # Esegui i test
    if run_python:
        success &= run_python_tests(args)
    
    if run_frontend:
        success &= run_frontend_tests(args)
    
    if run_integration and not args.python_only and not args.frontend_only:
        success &= run_integration_tests(args)
    
    # Genera report di coverage
    if args.coverage and success:
        generate_coverage_report()
    
    print("=" * 50)
    if success:
        print("🎉 Tutti i test completati con successo!")
        return 0
    else:
        print("💥 Alcuni test sono falliti!")
        return 1


if __name__ == "__main__":
    sys.exit(main())