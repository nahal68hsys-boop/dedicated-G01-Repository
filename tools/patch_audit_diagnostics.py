from pathlib import Path

runner = Path('tools/g01_v115_finalize.py')
source = runner.read_text(encoding='utf-8')
old = '''        def instrumented_run_step_cmd(cmd, cwd, log_file=None, timeout=120):
            output = original_run_step_cmd(cmd, cwd, log_file=log_file, timeout=timeout)
            cmd_text = " ".join(str(part) for part in cmd)
'''
new = '''        def instrumented_run_step_cmd(cmd, cwd, log_file=None, timeout=120):
            cmd_text = " ".join(str(part) for part in cmd)
            try:
                output = original_run_step_cmd(cmd, cwd, log_file=log_file, timeout=timeout)
            except Exception as exc:
                if "audit_cross_documents.py" in cmd_text:
                    report_path = Path(cwd) / "evidence/document-validation/CROSS_DOCUMENT_AUDIT_REPORT.md"
                    report_text = report_path.read_text(encoding="utf-8") if report_path.is_file() else "<audit report was not generated>"
                    diagnostic_path = Path(cwd) / "evidence/document-validation/logs/CROSS_DOCUMENT_AUDIT_FAILURE_DIAGNOSTIC.md"
                    diagnostic_path.parent.mkdir(parents=True, exist_ok=True)
                    diagnostic_path.write_text(report_text, encoding="utf-8")
                    raise RuntimeError(
                        f"Cross-document audit command failed: {exc}\\n"
                        "--- FULL CROSS-DOCUMENT AUDIT CHECK DETAILS ---\\n"
                        f"{report_text}\\n"
                        f"Diagnostic saved at {diagnostic_path}"
                    ) from exc
                raise
'''
if source.count(old) != 1:
    raise SystemExit(f'expected one wrapper to patch, found {source.count(old)}')
runner.write_text(source.replace(old, new), encoding='utf-8')
print('Patched runner to surface complete cross-document audit report on failures.')
