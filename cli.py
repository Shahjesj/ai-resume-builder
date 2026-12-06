"""CLI for AI Resume Builder & ATS Checker."""
import argparse, json, sys
from app.ats import ats_score, match_job, rewrite_bullets
from app.builder import build_resume_pdf


def main():
    p = argparse.ArgumentParser(prog="resume-builder")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("ats"); a.add_argument("file")
    m = sub.add_parser("match"); m.add_argument("resume"); m.add_argument("job")
    r = sub.add_parser("rewrite"); r.add_argument("bullets", nargs="+")
    b = sub.add_parser("build"); b.add_argument("json_file"); b.add_argument("--output", default="resume.pdf")
    args = p.parse_args()
    if args.cmd == "ats":
        text = open(args.file, encoding="utf-8", errors="ignore").read()
        print(json.dumps(ats_score(text), indent=2))
    elif args.cmd == "match":
        print(json.dumps(match_job(open(args.resume).read(), open(args.job).read()), indent=2))
    elif args.cmd == "rewrite":
        print(json.dumps(rewrite_bullets(args.bullets), indent=2))
    elif args.cmd == "build":
        data = json.load(open(args.json_file))
        open(args.output, "wb").write(build_resume_pdf(data))
        print(f"Wrote {args.output}")

if __name__ == "__main__":
    main()
