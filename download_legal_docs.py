#!/usr/bin/env python3
"""
Indian Kanoon Free Tier Downloader
Downloads 750-800 core legal documents using free API tier
"""

import os
import subprocess
import sys
import time
from datetime import datetime

# API Token
API_TOKEN = "3c1e96842ad4e3a35db3663d71201d3e6b17d4f9"
BASE_DIR = "data/indian_kanoon_free_tier"

# Download batches configuration
BATCHES = [
    # PHASE 1: CORE ACTS & STATUTES
    {
        "name": "Industrial Disputes Act 1947",
        "dir": "01_industrial_disputes_act",
        "query": "Industrial Disputes Act 1947",
        "pages": 15,
        "fromdate": "01-01-1947",
        "todate": "11-10-2025",
        "phase": 1,
        "priority": "CRITICAL"
    },
    {
        "name": "Factories Act 1948",
        "dir": "02_factories_act",
        "query": "Factories Act 1948",
        "pages": 10,
        "fromdate": "01-01-1948",
        "todate": "11-10-2025",
        "phase": 1,
        "priority": "HIGH"
    },
    {
        "name": "Payment of Wages Act 1936",
        "dir": "03_payment_wages_act",
        "query": "Payment of Wages Act 1936",
        "pages": 10,
        "fromdate": "01-01-1936",
        "todate": "11-10-2025",
        "phase": 1,
        "priority": "HIGH"
    },
    {
        "name": "Minimum Wages Act 1948",
        "dir": "04_minimum_wages_act",
        "query": "Minimum Wages Act 1948",
        "pages": 10,
        "fromdate": "01-01-1948",
        "todate": "11-10-2025",
        "phase": 1,
        "priority": "HIGH"
    },
    {
        "name": "Payment of Bonus Act 1965",
        "dir": "05_bonus_act",
        "query": "Payment of Bonus Act 1965",
        "pages": 8,
        "fromdate": "01-01-1965",
        "todate": "11-10-2025",
        "phase": 1,
        "priority": "MEDIUM"
    },
    {
        "name": "Payment of Gratuity Act 1972",
        "dir": "06_gratuity_act",
        "query": "Payment of Gratuity Act 1972",
        "pages": 8,
        "fromdate": "01-01-1972",
        "todate": "11-10-2025",
        "phase": 1,
        "priority": "MEDIUM"
    },
    {
        "name": "POSH Act 2013",
        "dir": "07_posh_act",
        "query": "Sexual Harassment of Women at Workplace Act 2013",
        "pages": 10,
        "fromdate": "01-01-2013",
        "todate": "11-10-2025",
        "phase": 1,
        "priority": "CRITICAL"
    },
    {
        "name": "Contract Labour Act 1970",
        "dir": "08_contract_labour_act",
        "query": "Contract Labour Regulation and Abolition Act 1970",
        "pages": 8,
        "fromdate": "01-01-1970",
        "todate": "11-10-2025",
        "phase": 1,
        "priority": "HIGH"
    },
    
    # PHASE 2: SUPREME COURT LANDMARK CASES
    {
        "name": "SC Termination Cases",
        "dir": "09_sc_termination",
        "query": "termination wrongful dismissal reinstatement",
        "pages": 20,
        "fromdate": "01-01-2000",
        "todate": "11-10-2025",
        "phase": 2,
        "priority": "CRITICAL"
    },
    {
        "name": "SC Unfair Labor Practice",
        "dir": "10_sc_unfair_practice",
        "query": "unfair labor practice industrial dispute",
        "pages": 15,
        "fromdate": "01-01-2000",
        "todate": "11-10-2025",
        "phase": 2,
        "priority": "HIGH"
    },
    {
        "name": "SC Retrenchment Cases",
        "dir": "11_sc_retrenchment",
        "query": "retrenchment layoff compensation",
        "pages": 12,
        "fromdate": "01-01-2000",
        "todate": "11-10-2025",
        "phase": 2,
        "priority": "HIGH"
    },
    {
        "name": "SC Sexual Harassment",
        "dir": "12_sc_sexual_harassment",
        "query": "sexual harassment POSH Vishaka workplace",
        "pages": 12,
        "fromdate": "01-01-1997",
        "todate": "11-10-2025",
        "phase": 2,
        "priority": "CRITICAL"
    },
    {
        "name": "SC Contract Labour",
        "dir": "13_sc_contract_labour",
        "query": "contract labour principal employer regularization",
        "pages": 15,
        "fromdate": "01-01-2000",
        "todate": "11-10-2025",
        "phase": 2,
        "priority": "HIGH"
    },
    {
        "name": "SC Natural Justice",
        "dir": "14_sc_natural_justice",
        "query": "departmental enquiry domestic enquiry natural justice",
        "pages": 12,
        "fromdate": "01-01-2000",
        "todate": "11-10-2025",
        "phase": 2,
        "priority": "MEDIUM"
    },
    {
        "name": "SC Wages & Benefits",
        "dir": "15_sc_wages_benefits",
        "query": "minimum wages gratuity bonus provident fund arrears",
        "pages": 12,
        "fromdate": "01-01-2000",
        "todate": "11-10-2025",
        "phase": 2,
        "priority": "HIGH"
    },
    {
        "name": "SC Discrimination",
        "dir": "16_sc_discrimination",
        "query": "equal pay discrimination gender equal remuneration",
        "pages": 10,
        "fromdate": "01-01-2000",
        "todate": "11-10-2025",
        "phase": 2,
        "priority": "MEDIUM"
    },
    
    # PHASE 3: RECENT CRITICAL CASES (2020-2025)
    {
        "name": "Recent Employment",
        "dir": "17_recent_employment",
        "query": "employment termination service",
        "pages": 20,
        "fromdate": "01-01-2020",
        "todate": "11-10-2025",
        "phase": 3,
        "priority": "HIGH"
    },
    {
        "name": "Recent Industrial",
        "dir": "18_recent_industrial",
        "query": "industrial dispute labor",
        "pages": 15,
        "fromdate": "01-01-2020",
        "todate": "11-10-2025",
        "phase": 3,
        "priority": "HIGH"
    },
    {
        "name": "Recent POSH",
        "dir": "19_recent_posh",
        "query": "sexual harassment workplace women",
        "pages": 10,
        "fromdate": "01-01-2020",
        "todate": "11-10-2025",
        "phase": 3,
        "priority": "MEDIUM"
    },
    {
        "name": "Recent Contract Labour",
        "dir": "20_recent_contract",
        "query": "contract labour regularisation absorption",
        "pages": 10,
        "fromdate": "01-01-2020",
        "todate": "11-10-2025",
        "phase": 3,
        "priority": "MEDIUM"
    },
    
    # PHASE 4: HIGH COURT CASES
    {
        "name": "Delhi High Court",
        "dir": "21_delhi_hc",
        "query": "employment termination",
        "pages": 15,
        "fromdate": "01-01-2018",
        "todate": "11-10-2025",
        "phase": 4,
        "priority": "MEDIUM"
    },
    {
        "name": "Bombay High Court",
        "dir": "22_bombay_hc",
        "query": "employment industrial",
        "pages": 12,
        "fromdate": "01-01-2018",
        "todate": "11-10-2025",
        "phase": 4,
        "priority": "MEDIUM"
    },
    {
        "name": "Karnataka High Court",
        "dir": "23_karnataka_hc",
        "query": "employment service termination",
        "pages": 10,
        "fromdate": "01-01-2018",
        "todate": "11-10-2025",
        "phase": 4,
        "priority": "MEDIUM"
    }
]

def print_header():
    print("╔════════════════════════════════════════════════════════════╗")
    print("║  🚀 INDIAN KANOON FREE TIER MAXIMIZER                     ║")
    print("║  Goal: Download 750-800 core legal documents              ║")
    print("║  Budget: 1,000 free API requests                          ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print()

def print_phase_header(phase_num):
    phases = {
        1: ("CORE ACTS & STATUTES", "~150 documents, ~200 requests"),
        2: ("SUPREME COURT LANDMARK CASES", "~250 documents, ~300 requests"),
        3: ("RECENT CRITICAL CASES (2020-2025)", "~200 documents, ~250 requests"),
        4: ("HIGH COURT CASES", "~150 documents, ~180 requests")
    }
    
    title, estimate = phases.get(phase_num, ("UNKNOWN", "Unknown"))
    
    print()
    print("═══════════════════════════════════════════════════════════")
    print(f"   PHASE {phase_num}: {title}")
    print(f"   Expected: {estimate}")
    print("═══════════════════════════════════════════════════════════")
    print()

def download_batch(batch_num, total_batches, batch_config):
    """Download a single batch of documents"""
    
    print(f"📥 [{batch_num}/{total_batches}] Downloading: {batch_config['name']}...")
    print(f"   Query: {batch_config['query']}")
    print(f"   Max Pages: {batch_config['pages']} (expect ~{batch_config['pages'] * 10} results)")
    print(f"   Priority: {batch_config['priority']}")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    # Create directory
    output_dir = os.path.join(BASE_DIR, batch_config['dir'])
    os.makedirs(output_dir, exist_ok=True)
    
    # Build command
    cmd = [
        "python", "ikapi.py",
        "-s", API_TOKEN,
        "-D", output_dir,
        "-q", batch_config['query'],
        "-p", str(batch_config['pages']),
        "-f", batch_config['fromdate'],
        "-t", batch_config['todate'],
        "--pathbysrc",
        "--maxcites", "20",
        "--maxcitedby", "10",
        "--workers", "2"
    ]
    
    # Run download
    start_time = time.time()
    try:
        result = subprocess.run(cmd, capture_output=False, text=True, check=True)
        elapsed = time.time() - start_time
        print(f"✅ Complete! ({elapsed:.1f}s)")
        print()
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        print()
        return False
    except KeyboardInterrupt:
        print("\n⚠️  Download interrupted by user")
        return False

def count_downloaded_files():
    """Count total JSON files downloaded"""
    count = 0
    if os.path.exists(BASE_DIR):
        for root, dirs, files in os.walk(BASE_DIR):
            count += sum(1 for f in files if f.endswith('.json') and 'toc' not in f)
    return count

def print_summary(successful, failed, total_files):
    """Print final summary"""
    print()
    print("╔════════════════════════════════════════════════════════════╗")
    print("║  ✅ DOWNLOAD COMPLETE!                                    ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print()
    
    print("📊 DOWNLOAD STATISTICS:")
    print(f"   Total JSON files: {total_files}")
    print(f"   Successful batches: {successful}")
    print(f"   Failed batches: {failed}")
    print(f"   Storage location: {BASE_DIR}")
    print()
    
    print("📈 ESTIMATED COVERAGE:")
    print("   ✅ Core Acts/Statutes: ~150 documents")
    print("   ✅ SC Landmark Cases: ~250 documents")
    print("   ✅ Recent Cases (2020-2025): ~200 documents")
    print("   ✅ High Court Cases: ~150 documents")
    print("   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"   TOTAL: ~{total_files} CORE LEGAL DOCUMENTS")
    print()
    
    print("🎯 API USAGE ESTIMATE:")
    print(f"   Searches: ~{successful * 10} requests")
    print(f"   Document fetches: ~{total_files} requests")
    print("   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"   TOTAL: ~{successful * 10 + total_files} requests")
    print()
    
    print("🚀 NEXT STEPS:")
    print(f"   1. Review downloaded files in: {BASE_DIR}")
    print(f"   2. Run importer: python backend/scripts/ikapi_to_pgvector.py {BASE_DIR}")
    print("   3. Test legal AI with clean data!")
    print()

def main():
    """Main download orchestrator"""
    print_header()
    
    # Track progress
    successful = 0
    failed = 0
    total_batches = len(BATCHES)
    current_phase = 0
    
    # Download each batch
    for i, batch in enumerate(BATCHES, 1):
        # Print phase header if starting new phase
        if batch['phase'] != current_phase:
            current_phase = batch['phase']
            print_phase_header(current_phase)
        
        # Download batch
        success = download_batch(i, total_batches, batch)
        
        if success:
            successful += 1
        else:
            failed += 1
            response = input("❓ Continue with next batch? (y/n): ")
            if response.lower() != 'y':
                print("⚠️  Download stopped by user")
                break
    
    # Count files and print summary
    total_files = count_downloaded_files()
    print_summary(successful, failed, total_files)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Download interrupted by user")
        total_files = count_downloaded_files()
        print(f"\n📊 Downloaded {total_files} documents before interruption")
        sys.exit(1)
