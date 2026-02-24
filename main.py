import argparse
import os
import sys
from dotenv import load_dotenv
from extractor import Extractor
from metadata_builder import MetadataBuilder
from analyzer import Analyzer
from comparator import Comparator
from reporter import Reporter

def main():
    parser = argparse.ArgumentParser(description="Android Code Architecture Analyzer")
    parser.add_argument("zip1", help="Path to the first Android project ZIP file")
    parser.add_argument("--zip2", help="Path to the second Android project ZIP file (optional for comparison)")
    parser.add_argument("--api-key", help="OpenAI API Key (or set OPENAI_API_KEY env var)")
    parser.add_argument("--base-url", help="OpenAI Base URL (optional)")
    
    args = parser.parse_args()
    load_dotenv()

    api_key = args.api_key or os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Error: OpenAI API Key is required. Provide via --api-key or OPENAI_API_KEY environment variable.")
        sys.exit(1)

    extractor = Extractor()
    builder = MetadataBuilder()
    analyzer = Analyzer(api_key, base_url=args.base_url)
    comparator = Comparator()
    reporter = Reporter()

    try:
        # Process Zip 1
        print(f"Processing {args.zip1}...")
        path1 = extractor.extract_zip(args.zip1)
        files1 = extractor.get_relevant_files(path1)
        metadata1 = builder.analyze_files(files1)
        report1 = analyzer.analyze(metadata1)
        reporter.save_report(report1, "report_1.json")

        if args.zip2:
            # Process Zip 2
            print(f"Processing {args.zip2} for comparison...")
            path2 = extractor.extract_zip(args.zip2)
            files2 = extractor.get_relevant_files(path2)
            metadata2 = builder.analyze_files(files2)
            report2 = analyzer.analyze(metadata2)
            reporter.save_report(report2, "report_2.json")

            # Compare
            print("Generating synthesized comparison report...")
            comparison = comparator.compare(report1, report2)
            reporter.save_comparison(comparison, "comparison.json")

        print("\nAnalysis complete!")

    finally:
        print("Cleaning up temporary files...")
        extractor.cleanup()

if __name__ == "__main__":
    main()
