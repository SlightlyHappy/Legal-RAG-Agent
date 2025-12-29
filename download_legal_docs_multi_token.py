#!/usr/bin/env python3
"""
Multi-Token Indian Kanoon Downloader with Smart Rotation
Maximizes free tier usage across multiple API tokens with stealth features.
"""

import subprocess
import time
import os
import sys
import random
from pathlib import Path

# ============================================================================
# MULTI-TOKEN CONFIGURATION
# ============================================================================

API_TOKENS = [
    "3c1e96842ad4e3a35db3663d71201d3e6b17d4f9",  # Original (exhausted)
    "2a4f4f197654c3d411af5c53bee7ba80c36e832d",  # Token 2
    "fe77b96f2b20a5263bfde2192e125e5a2d5d0efe",  # Token 3
]

# Safety limits per token (conservative to avoid detection)
MAX_SEARCHES_PER_TOKEN = 100      # Limit searches per token
MAX_DOWNLOADS_PER_TOKEN = 800     # Limit doc downloads per token
COOLDOWN_BETWEEN_TOKENS = 5       # Seconds between token switches
REQUEST_DELAY_MIN = 0.5           # Min delay between requests (seconds)
REQUEST_DELAY_MAX = 2.0           # Max delay between requests (seconds)

# ============================================================================
# COMPREHENSIVE DOWNLOAD BATCHES - MAXIMUM COVERAGE
# ============================================================================

BATCHES = [
    # ===================================================================
    # PHASE 1: CORE INDIAN LABOR ACTS (CRITICAL PRIORITY)
    # ===================================================================
    {
        "name": "Industrial Disputes Act 1947",
        "query": "Industrial Disputes Act 1947",
        "max_pages": 30,  # Increased from 15
        "priority": "CRITICAL",
        "category": "core_acts"
    },
    {
        "name": "Factories Act 1948",
        "query": "Factories Act 1948",
        "max_pages": 20,  # Increased from 10
        "priority": "HIGH",
        "category": "core_acts"
    },
    {
        "name": "Payment of Wages Act 1936",
        "query": "Payment of Wages Act 1936",
        "max_pages": 20,
        "priority": "HIGH",
        "category": "core_acts"
    },
    {
        "name": "Minimum Wages Act 1948",
        "query": "Minimum Wages Act 1948",
        "max_pages": 20,
        "priority": "HIGH",
        "category": "core_acts"
    },
    {
        "name": "Payment of Bonus Act 1965",
        "query": "Payment of Bonus Act 1965",
        "max_pages": 15,
        "priority": "MEDIUM",
        "category": "core_acts"
    },
    {
        "name": "Payment of Gratuity Act 1972",
        "query": "Payment of Gratuity Act 1972",
        "max_pages": 15,
        "priority": "MEDIUM",
        "category": "core_acts"
    },
    {
        "name": "POSH Act 2013",
        "query": "Sexual Harassment of Women at Workplace Act 2013",
        "max_pages": 20,
        "priority": "CRITICAL",
        "category": "core_acts"
    },
    {
        "name": "Contract Labour Act 1970",
        "query": "Contract Labour Regulation and Abolition Act 1970",
        "max_pages": 15,
        "priority": "HIGH",
        "category": "core_acts"
    },
    {
        "name": "Trade Unions Act 1926",
        "query": "Trade Unions Act 1926",
        "max_pages": 12,
        "priority": "MEDIUM",
        "category": "core_acts"
    },
    {
        "name": "Employees State Insurance Act 1948",
        "query": "Employees State Insurance Act 1948",
        "max_pages": 12,
        "priority": "MEDIUM",
        "category": "core_acts"
    },
    
    # ===================================================================
    # PHASE 2: SUPREME COURT LANDMARK CASES
    # ===================================================================
    {
        "name": "SC Termination Cases",
        "query": "termination wrongful dismissal reinstatement Supreme Court",
        "max_pages": 30,
        "priority": "CRITICAL",
        "category": "sc_cases"
    },
    {
        "name": "SC Unfair Labor Practice",
        "query": "unfair labor practice industrial dispute Supreme Court",
        "max_pages": 25,
        "priority": "HIGH",
        "category": "sc_cases"
    },
    {
        "name": "SC Retrenchment Cases",
        "query": "retrenchment layoff compensation Supreme Court",
        "max_pages": 20,
        "priority": "HIGH",
        "category": "sc_cases"
    },
    {
        "name": "SC Sexual Harassment",
        "query": "sexual harassment POSH Vishaka workplace Supreme Court",
        "max_pages": 20,
        "priority": "CRITICAL",
        "category": "sc_cases"
    },
    {
        "name": "SC Contract Labour",
        "query": "contract labour principal employer regularization Supreme Court",
        "max_pages": 25,
        "priority": "HIGH",
        "category": "sc_cases"
    },
    {
        "name": "SC Natural Justice",
        "query": "departmental enquiry domestic enquiry natural justice Supreme Court",
        "max_pages": 20,
        "priority": "MEDIUM",
        "category": "sc_cases"
    },
    {
        "name": "SC Wages & Benefits",
        "query": "minimum wages gratuity bonus provident fund arrears Supreme Court",
        "max_pages": 20,
        "priority": "HIGH",
        "category": "sc_cases"
    },
    {
        "name": "SC Discrimination",
        "query": "equal pay discrimination gender equal remuneration Supreme Court",
        "max_pages": 15,
        "priority": "MEDIUM",
        "category": "sc_cases"
    },
    {
        "name": "SC Strike & Lockout",
        "query": "strike lockout illegal legal Supreme Court",
        "max_pages": 15,
        "priority": "MEDIUM",
        "category": "sc_cases"
    },
    {
        "name": "SC Service Conditions",
        "query": "service conditions employment terms Supreme Court",
        "max_pages": 20,
        "priority": "HIGH",
        "category": "sc_cases"
    },
    
    # ===================================================================
    # PHASE 3: RECENT CRITICAL CASES (2020-2025)
    # ===================================================================
    {
        "name": "Recent Employment Law 2023-2025",
        "query": "employment termination service 2023 OR 2024 OR 2025",
        "max_pages": 25,
        "priority": "HIGH",
        "category": "recent"
    },
    {
        "name": "Recent Industrial Disputes 2022-2024",
        "query": "industrial dispute labor 2022 OR 2023 OR 2024",
        "max_pages": 20,
        "priority": "HIGH",
        "category": "recent"
    },
    {
        "name": "Recent POSH Cases 2020-2024",
        "query": "sexual harassment workplace women 2020 OR 2021 OR 2022 OR 2023 OR 2024",
        "max_pages": 15,
        "priority": "MEDIUM",
        "category": "recent"
    },
    {
        "name": "Recent Contract Labour 2021-2024",
        "query": "contract labour regularisation absorption 2021 OR 2022 OR 2023 OR 2024",
        "max_pages": 15,
        "priority": "MEDIUM",
        "category": "recent"
    },
    {
        "name": "Recent COVID Employment 2020-2022",
        "query": "covid pandemic employment termination wages 2020 OR 2021 OR 2022",
        "max_pages": 20,
        "priority": "HIGH",
        "category": "recent"
    },
    
    # ===================================================================
    # PHASE 4: HIGH COURT CASES (MAJOR JURISDICTIONS)
    # ===================================================================
    {
        "name": "Delhi High Court Employment",
        "query": "employment termination Delhi High Court",
        "max_pages": 25,
        "priority": "MEDIUM",
        "category": "high_courts"
    },
    {
        "name": "Bombay High Court Industrial",
        "query": "industrial dispute employment Bombay High Court",
        "max_pages": 20,
        "priority": "MEDIUM",
        "category": "high_courts"
    },
    {
        "name": "Karnataka High Court Labor",
        "query": "employment service termination Karnataka High Court",
        "max_pages": 15,
        "priority": "MEDIUM",
        "category": "high_courts"
    },
    {
        "name": "Madras High Court Employment",
        "query": "employment industrial Madras High Court",
        "max_pages": 15,
        "priority": "MEDIUM",
        "category": "high_courts"
    },
    {
        "name": "Gujarat High Court Labor",
        "query": "employment labor industrial Gujarat High Court",
        "max_pages": 12,
        "priority": "LOW",
        "category": "high_courts"
    },
    
    # ===================================================================
    # PHASE 5: SPECIALIZED TOPICS
    # ===================================================================
    {
        "name": "Maternity Benefits",
        "query": "maternity benefit leave pregnancy Maternity Benefit Act",
        "max_pages": 15,
        "priority": "MEDIUM",
        "category": "specialized"
    },
    {
        "name": "Apprenticeship & Training",
        "query": "apprentice training stipend Apprentices Act",
        "max_pages": 10,
        "priority": "LOW",
        "category": "specialized"
    },
    {
        "name": "Provident Fund",
        "query": "provident fund EPF PF withdrawal Employees Provident Fund",
        "max_pages": 15,
        "priority": "MEDIUM",
        "category": "specialized"
    },
    {
        "name": "Workmen Compensation",
        "query": "workmen compensation injury death Workmen Compensation Act",
        "max_pages": 15,
        "priority": "MEDIUM",
        "category": "specialized"
    },
    {
        "name": "Labour Welfare",
        "query": "labour welfare fund establishment Labour Welfare Fund",
        "max_pages": 10,
        "priority": "LOW",
        "category": "specialized"
    },
]

# ============================================================================
# DOWNLOAD ORCHESTRATOR WITH SMART TOKEN ROTATION
# ============================================================================

class SmartTokenRotator:
    """Manages multiple API tokens with intelligent rotation."""
    
    def __init__(self, tokens):
        self.tokens = tokens
        self.current_token_idx = 0
        self.token_stats = {token: {"searches": 0, "downloads": 0} for token in tokens}
        self.total_searches = 0
        self.total_downloads = 0
    
    def get_current_token(self):
        """Get the current active token."""
        return self.tokens[self.current_token_idx]
    
    def should_rotate(self, searches_needed=1, downloads_needed=10):
        """Check if we should rotate to next token."""
        current_token = self.get_current_token()
        stats = self.token_stats[current_token]
        
        # Check if approaching limits
        if (stats["searches"] + searches_needed >= MAX_SEARCHES_PER_TOKEN or
            stats["downloads"] + downloads_needed >= MAX_DOWNLOADS_PER_TOKEN):
            return True
        
        return False
    
    def rotate_token(self):
        """Rotate to next available token."""
        old_token = self.get_current_token()
        old_idx = self.current_token_idx
        
        # Find next token with capacity
        for i in range(1, len(self.tokens)):
            next_idx = (self.current_token_idx + i) % len(self.tokens)
            next_token = self.tokens[next_idx]
            stats = self.token_stats[next_token]
            
            if (stats["searches"] < MAX_SEARCHES_PER_TOKEN and
                stats["downloads"] < MAX_DOWNLOADS_PER_TOKEN):
                self.current_token_idx = next_idx
                print(f"\n[ROTATE] TOKEN: {old_idx + 1} -> {next_idx + 1}")
                print(f"   Token {old_idx + 1} stats: {stats['searches']} searches, {stats['downloads']} downloads")
                print(f"   Cooling down for {COOLDOWN_BETWEEN_TOKENS}s...")
                time.sleep(COOLDOWN_BETWEEN_TOKENS)
                return True
        
        print(f"\n[WARNING] All tokens exhausted!")
        return False
    
    def record_usage(self, searches=0, downloads=0):
        """Record API usage for current token."""
        current_token = self.get_current_token()
        self.token_stats[current_token]["searches"] += searches
        self.token_stats[current_token]["downloads"] += downloads
        self.total_searches += searches
        self.total_downloads += downloads
    
    def print_stats(self):
        """Print usage statistics for all tokens."""
        print("\n" + "=" * 60)
        print("TOKEN USAGE STATISTICS")
        print("=" * 60)
        
        for idx, token in enumerate(self.tokens, 1):
            stats = self.token_stats[token]
            print(f"Token {idx}: {stats['searches']:3d} searches, {stats['downloads']:4d} downloads")
        
        print("-" * 60)
        print(f"TOTAL:   {self.total_searches:3d} searches, {self.total_downloads:4d} downloads")
        print("=" * 60)


def count_downloaded_files(directory="data/indian_kanoon_free_tier"):
    """Count total JSON files downloaded."""
    if not os.path.exists(directory):
        return 0
    
    count = 0
    for root, dirs, files in os.walk(directory):
        count += sum(1 for f in files if f.endswith('.json'))
    
    return count


def download_batch(batch, token, batch_num, total_batches):
    """Download a single batch with the given token."""
    
    print(f"\n>> [{batch_num}/{total_batches}] Downloading: {batch['name']}...")
    print(f"   Query: {batch['query']}")
    print(f"   Max Pages: {batch['max_pages']} (expect ~{batch['max_pages'] * 10} results)")
    print(f"   Priority: {batch['priority']}")
    print(f"   Category: {batch['category']}")
    print("-" * 60)
    
    # Add human-like delay before batch
    delay = random.uniform(REQUEST_DELAY_MIN, REQUEST_DELAY_MAX)
    time.sleep(delay)
    
    # Build ikapi.py command
    cmd = [
        "python", "ikapi.py",
        "-t", token,
        "-d", "data/indian_kanoon_free_tier",
        "-q", batch["query"],
        "-m", str(batch["max_pages"]),
        "--maxcites", "5",
        "--maxcitedby", "5"
    ]
    
    try:
        # Run download
        start_time = time.time()
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout per batch
        )
        
        elapsed = time.time() - start_time
        
        # Check for errors in output
        output = result.stdout + result.stderr
        
        if "You do not have permission" in output or "errmsg" in output.lower():
            print(f"[X] API Error detected! Token may be exhausted.")
            return False, 0
        
        print(f"[OK] Complete! ({elapsed:.1f}s)")
        
        # Estimate downloads (rough heuristic)
        estimated_downloads = batch['max_pages'] * 8  # Conservative estimate
        return True, estimated_downloads
        
    except subprocess.TimeoutExpired:
        print(f"⏱️  Timeout after 5 minutes")
        return False, 0
    except Exception as e:
        print(f"❌ Error: {e}")
        return False, 0


def main():
    """Main download orchestrator with multi-token rotation."""
    
    print("=" * 62)
    print("  INDIAN KANOON MULTI-TOKEN MAXIMIZER")
    print("  Goal: Download MAXIMUM legal documents")
    print("  Strategy: Smart token rotation + stealth delays")
    print("=" * 62)
    print()
    
    # Initialize token rotator
    rotator = SmartTokenRotator(API_TOKENS)
    
    print(f"[STATS] Configuration:")
    print(f"   Total Tokens: {len(API_TOKENS)}")
    print(f"   Total Batches: {len(BATCHES)}")
    print(f"   Max Downloads per Token: {MAX_DOWNLOADS_PER_TOKEN}")
    print(f"   Max Searches per Token: {MAX_SEARCHES_PER_TOKEN}")
    print(f"   Request Delay: {REQUEST_DELAY_MIN}-{REQUEST_DELAY_MAX}s")
    print()
    
    # Starting file count
    start_count = count_downloaded_files()
    print(f"[INFO] Starting with {start_count} existing files\n")
    
    successful_batches = 0
    failed_batches = 0
    
    # Group batches by category
    categories = {}
    for batch in BATCHES:
        cat = batch['category']
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(batch)
    
    # Process batches by category
    batch_num = 0
    for category, batches in categories.items():
        print("\n" + "═" * 60)
        print(f"   CATEGORY: {category.upper().replace('_', ' ')}")
        print(f"   Batches: {len(batches)}")
        print("═" * 60)
        
        for batch in batches:
            batch_num += 1
            
            # Check if we should rotate token
            if rotator.should_rotate(searches_needed=1, downloads_needed=batch['max_pages'] * 10):
                if not rotator.rotate_token():
                    print("\n[WARNING] All tokens exhausted. Stopping.")
                    break
            
            # Download batch with current token
            current_token = rotator.get_current_token()
            success, estimated_downloads = download_batch(
                batch, current_token, batch_num, len(BATCHES)
            )
            
            if success:
                successful_batches += 1
                rotator.record_usage(searches=1, downloads=estimated_downloads)
            else:
                failed_batches += 1
                # Try rotating on failure
                if not rotator.rotate_token():
                    print("\n[WARNING] Cannot rotate token. Stopping.")
                    break
    
    # Final statistics
    final_count = count_downloaded_files()
    new_downloads = final_count - start_count
    
    print("\n")
    print("=" * 62)
    print("  DOWNLOAD SESSION COMPLETE!")
    print("=" * 62)
    print()
    
    print(f"[STATS] DOWNLOAD STATISTICS:")
    print(f"   Starting files: {start_count}")
    print(f"   Final files: {final_count}")
    print(f"   NEW downloads: {new_downloads}")
    print(f"   Successful batches: {successful_batches}")
    print(f"   Failed batches: {failed_batches}")
    print(f"   Storage location: data/indian_kanoon_free_tier")
    print()
    
    rotator.print_stats()
    
    print("\n[NEXT STEPS]")
    print("   1. Review downloaded files")
    print("   2. Run importer: python backend/scripts/ikapi_to_pgvector.py")
    print("   3. Test legal AI with comprehensive clean data!")
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[INTERRUPTED] Download interrupted by user")
        print("\n[STATS] DOWNLOAD STATISTICS:")
        print(f"   Total JSON files: {count_downloaded_files()}")
        sys.exit(0)
