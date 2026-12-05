#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


class FrameworkUnpacker:
    def __init__(
        self,
        mode: str = "dsv16",
        android_version: int = 16,
        input_dir: Path = Path("work/input"),
        output_dir: Path = Path("work/output"),
        fps_dir: Path = Path("assets/fps"),
        tools_dir: Path = Path("tools"),
        java_heap: str = "",
    ):
        self.mode = mode
        self.android_version = android_version

        self.base_dir = Path.cwd()
        self.input_dir = Path(input_dir)
        self.fps_dir = Path(fps_dir)
        self.output_dir = Path(output_dir)
        self.tools_dir = Path(tools_dir)

        self.input_dir.mkdir(parents=True, exist_ok=True)
        self.fps_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        default_heap = "-Xmx2048m"
        default_api = 36 if android_version >= 16 else 35
        default_smali_api = 33

        if self.mode == "sysfix":
            self.report_name = "sysfix_report.json"
        elif self.mode == "fpsprops":
            self.report_name = "unlock_fps_report.json"
        elif self.mode == "devicelevel":
            self.report_name = "devicelevel_report.json"
        elif self.mode == "oneplus_clock":
            self.report_name = "oneplus_clock_report.json"
        elif self.mode == "fix_notif_delay":
            self.report_name = "fix_notif_delay_report.json"
        else:
            self.report_name = "dsv_a16_report.json"

        self.api_level = int(
            os.environ.get(
                "DSV_A16_ANDROID_API",
                os.environ.get("DSV_ANDROID_API", str(default_api)),
            )
        )
        self.smali_api_level = int(
            os.environ.get(
                "DSV_A16_SMALI_API",
                os.environ.get("DSV_SMALI_API", str(default_smali_api)),
            )
        )

        self._tmp_handle = tempfile.TemporaryDirectory(prefix=f"ci_{self.mode}_")
        self.work_dir = Path(self._tmp_handle.name)
        self.current_dir = self.work_dir

        self.smali_jar = self._resolve_tool("smali.jar")
        self.baksmali_jar = self._resolve_tool("baksmali.jar")
        self.java_mem_flag = self._detect_java_heap(default_heap, java_heap)

        if self.mode == "sysfix":
            self.target_jars = ["services.jar"]
        elif self.mode == "fpsprops":
            self.target_jars = ["framework.jar"]
        elif self.mode == "devicelevel":
            self.target_jars = ["MiuiBooster.jar"]
        elif self.mode == "oneplus_clock":
            self.target_jars = ["MiuiSystemUI.apk"]
        elif self.mode == "fix_notif_delay":
            self.target_jars = ["PowerKeeper.apk", "miui-services.jar", "MiuiSystemUI.apk"]
        else:
            self.target_jars = [
                "framework.jar",
                "services.jar",
                "miui-services.jar",
            ]

        self.unpack_dirs = {
            "framework.jar": "framework_unpacked",
            "services.jar": "services_unpacked",
            "miui-services.jar": "miui_services_unpacked",
            "MiuiBooster.jar": "miui_booster_unpacked",
            "MiuiSystemUI.apk": "miui_systemui_unpacked",
            "PowerKeeper.apk": "powerkeeper_unpacked",
        }

        self.patch_report = {
            "mode": self.mode,
            "android_version": self.android_version,
            "api_level": self.api_level,
            "input_dir": str(self.input_dir),
            "output_dir": str(self.output_dir),
            "patched_files": [],
            "skipped_files": [],
            "warnings": [],
        }

    def _resolve_tool(self, filename: str) -> Path:
        env_key = "SMALI_JAR" if filename == "smali.jar" else "BAKSMALI_JAR"
        if os.environ.get(env_key):
            return Path(os.environ[env_key])
        candidates = [
            self.tools_dir / filename,
            self.base_dir / filename,
        ]
        for c in candidates:
            if c.exists():
                return c
        return self.tools_dir / filename

    def _detect_java_heap(self, default_heap: str, explicit_heap: str = "") -> str:
        raw = (explicit_heap or os.environ.get("DSV_JAVA_HEAP", "")).strip()
        if raw:
            return raw if raw.startswith("-Xmx") else f"-Xmx{raw}"
        return default_heap

    def check_tools(self) -> bool:
        ok = True
        if not self.smali_jar.exists():
            print(f"[ERRO] smali.jar nao encontrado em {self.smali_jar}")
            ok = False
        if not self.baksmali_jar.exists():
            print(f"[ERRO] baksmali.jar nao encontrado em {self.baksmali_jar}")
            ok = False
        if shutil.which("java") is None:
            print("[ERRO] 'java' nao encontrado no PATH")
            ok = False
        if self.mode == "fpsprops" and self._find_fps_smali() is None:
            print(
                f"[ERRO] Phone_GamesPropsUtils.smali nao encontrado em {self.fps_dir} "
                f"ou {self.base_dir}"
            )
            ok = False
        return ok

    def _find_fps_smali(self):
        candidates = [
            self.fps_dir / "Phone_GamesPropsUtils.smali",
            self.base_dir / "Phone_GamesPropsUtils.smali",
        ]
        for c in candidates:
            if c.exists() and c.is_file():
                return c
        if self.fps_dir.exists():
            for p in self.fps_dir.rglob("*.smali"):
                if p.is_file():
                    return p
        return None

    def prepare_input_jars(self) -> bool:
        copied_any = False
        for jar in self.target_jars:
            candidates = [
                self.input_dir / jar,
                self.base_dir / jar,
            ]
            if jar == "PowerKeeper.apk":
                candidates.extend([
                    self.input_dir / "powerkeeper.apk",
                    self.base_dir / "powerkeeper.apk",
                ])
            dst_work = self.current_dir / jar
            for src_file in candidates:
                if src_file.exists() and src_file.is_file():
                    shutil.copy2(src_file, dst_work)
                    print(f"  -> Origem de {jar}: {src_file}")
                    copied_any = True
                    break
        return copied_any

    def validate_strict_inputs(self) -> bool:
        allowed_names = set(self.target_jars)
        if "PowerKeeper.apk" in allowed_names:
            allowed_names.add("powerkeeper.apk")

        ignored_extra = {"out"}
        present_files = [
            p for p in self.input_dir.iterdir()
            if p.is_file() and p.name not in ignored_extra
        ]

        wrong_files = [
            p.name for p in present_files
            if p.name not in allowed_names
        ]
        if wrong_files:
            print(
                f"[ERRO] Arquivo(s) incompativel(is) com o modo '{self.mode}': "
                f"{', '.join(sorted(wrong_files))}"
            )
            print(f"[ERRO] Arquivos esperados para '{self.mode}': {', '.join(self.target_jars)}")
            return False

        missing_files = []
        for req in self.target_jars:
            found = (self.current_dir / req).exists()
            if not found and req == "PowerKeeper.apk":
                found = (self.current_dir / "powerkeeper.apk").exists()
            if not found:
                missing_files.append(req)

        if missing_files:
            print(
                f"[ERRO] Faltam arquivo(s) obrigatorio(s) para o modo '{self.mode}': "
                f"{', '.join(missing_files)}"
            )
            print(f"[ERRO] Total necessario para '{self.mode}': {', '.join(self.target_jars)}")
            return False

        return True

    def check_target_files(self):
        print(f"Pasta de entrada: {self.input_dir}")
        print(f"Pasta de destino: {self.output_dir}\n")

        self.prepare_input_jars()
        existing_files = []
        for jar in self.target_jars:
            if (self.current_dir / jar).exists():
                existing_files.append(jar)
                print(f"[OK] {jar} pronto")
            else:
                print(
                    f"[FALTA] {jar} nao encontrado. Coloque em {self.input_dir / jar} "
                    f"ou {self.base_dir / jar}."
                )
        if not existing_files:
            print("[ERRO] Nenhum arquivo necessario encontrado para executar esta opcao.")
        return existing_files

    def has_unpacked_dirs(self) -> bool:
        return any((self.current_dir / d).exists() for d in self.unpack_dirs.values())

    def unpack_jar(self, jar_file: str) -> bool:
        jar_path = self.current_dir / jar_file
        output_dir = self.current_dir / self.unpack_dirs[jar_file]
        print(f"\nExtraindo {jar_file}...")

        if output_dir.exists():
            shutil.rmtree(output_dir)
        output_dir.mkdir(exist_ok=True)

        try:
            with zipfile.ZipFile(jar_path, "r") as zip_ref:
                zip_ref.extractall(output_dir)
            print(f"[OK] {jar_file} extraido em {output_dir.name}")
            if not self.unpack_dex_files(output_dir, jar_file):
                return False
            return True
        except Exception as e:
            print(f"[ERRO] Falha ao extrair {jar_file}: {e}")
            return False

    def unpack_dex_files(self, jar_dir: Path, jar_name: str) -> bool:
        dex_files = sorted(
            jar_dir.rglob("*.dex"),
            key=lambda p: (0 if p.name == "classes.dex" else 1, p.name),
        )
        if not dex_files:
            print(f"[INFO] Sem arquivos DEX em {jar_name}")
            return True

        tasks = []
        for dex_file in dex_files:
            dex_name = dex_file.stem
            jar_unpack_dir = self.current_dir / self.unpack_dirs.get(jar_name, "")
            smali_dir = jar_unpack_dir / f"smali_{dex_name}"
            if smali_dir.exists():
                shutil.rmtree(smali_dir)
            smali_dir.mkdir(exist_ok=True)
            tasks.append((dex_file, smali_dir))

        all_ok = True
        max_workers = min(4, len(tasks))
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            futures = {
                pool.submit(self._run_baksmali, dex_file, smali_dir): (dex_file, smali_dir)
                for dex_file, smali_dir in tasks
            }
            for fut in as_completed(futures):
                dex_file, smali_dir = futures[fut]
                ok, err = fut.result()
                if ok:
                    print(f"  [OK] {dex_file.name} -> {smali_dir.name}")
                else:
                    all_ok = False
                    err_clean = (err or "falha no baksmali").strip().splitlines()[0]
                    print(f"  [ERRO] {dex_file.name}: {err_clean}")

        return all_ok

    def _run_baksmali(self, dex_path: Path, smali_dir: Path):
        try:
            cmd = [
                "java",
                self.java_mem_flag,
                "-jar",
                str(self.baksmali_jar),
                "d",
                str(dex_path),
                "-o",
                str(smali_dir),
            ]
            subprocess.run(cmd, capture_output=True, text=True, check=True)
            return True, ""
        except subprocess.CalledProcessError as e:
            return False, e.stderr or e.stdout or ""

    def _record_patch(self, label: str, detail: str):
        self.patch_report["patched_files"].append({"target": label, "detail": detail})
        print(f"  [PATCH] {label} ({detail})")

    def _record_skip(self, label: str, reason: str = "sem padrao correspondente"):
        self.patch_report["skipped_files"].append({"target": label, "reason": reason})
        print(f"  [SKIP] {label}: {reason}")

    def _list_smali_dirs(self, unpacked_root: Path):
        if not unpacked_root.exists():
            return []
        return sorted(
            (d for d in unpacked_root.iterdir() if d.is_dir() and d.name.startswith("smali_classes")),
            key=lambda p: (0 if p.name == "smali_classes" else 1, p.name),
        )

    def _apply_device_level_patch(self):
        mb = self.current_dir / "miui_booster_unpacked"
        if not mb.exists():
            self._record_skip("DeviceLevelUtils.smali", "miui_booster_unpacked nao encontrado")
            return

        targets = sorted(mb.rglob("DeviceLevelUtils.smali"))
        if not targets:
            self._record_skip("DeviceLevelUtils.smali", "nao encontrado em MiuiBooster.jar")
            return

        replacement_block = (
            ".method public initDeviceLevel()V\n"
            "    .registers 2\n\n"
            '    const-string v0, "v:1,c:3,g:3"\n\n'
            "    .line 130\n"
            "    invoke-direct {p0, v0}, Lcom/miui/performance/DeviceLevelUtils;->parseDeviceLevelList(Ljava/lang/String;)V\n\n"
            "    .line 140\n"
            "    return-void\n"
            ".end method"
        )
        method_pattern = re.compile(
            r"^[ \t]*\.method[^\r\n]*\binitDeviceLevel\(\)V\b[^\r\n]*\r?\n.*?^[ \t]*\.end method\b[^\r\n]*",
            flags=re.MULTILINE | re.DOTALL,
        )

        for tgt in targets:
            content = tgt.read_text(encoding="utf-8", errors="ignore")
            new_content, count = method_pattern.subn(replacement_block, content)
            if count > 0:
                tgt.write_text(new_content, encoding="utf-8")
                self._record_patch(tgt.name, f"initDeviceLevel()V substituido ({count} ocorrencia(s))")
            else:
                self._record_skip(tgt.name, "metodo initDeviceLevel()V nao encontrado")

    def _apply_oneplus_clock_patch(self):
        sysui = self.current_dir / "miui_systemui_unpacked"
        if not sysui.exists():
            self._record_skip("MiuiClock.smali", "miui_systemui_unpacked nao encontrado")
            return

        targets = sorted(sysui.rglob("MiuiClock.smali"))
        if not targets:
            self._record_skip("MiuiClock.smali", "nao encontrado em MiuiSystemUI.apk")
            return

        apply_red_hour_one_block = (
            ".method public final applyRedHourOne()V\n"
            "    .registers 10\n\n"
            "    invoke-virtual {p0}, Landroid/widget/TextView;->getText()Ljava/lang/CharSequence;\n"
            "    move-result-object v0\n\n"
            "    if-eqz v0, :cond_return\n\n"
            "    invoke-interface {v0}, Ljava/lang/CharSequence;->toString()Ljava/lang/String;\n"
            "    move-result-object v1\n\n"
            '    const-string v2, ":"\n'
            '    invoke-virtual {v1, v2}, Ljava/lang/String;->indexOf(Ljava/lang/String;)I\n'
            "    move-result v2\n\n"
            "    if-lez v2, :cond_return\n\n"
            '    const-string v5, " "\n'
            "    invoke-virtual {v1, v5, v2}, Ljava/lang/String;->lastIndexOf(Ljava/lang/String;I)I\n"
            "    move-result v5\n\n"
            "    add-int/lit8 v3, v5, 0x1\n\n"
            "    if-ge v3, v2, :cond_return\n\n"
            "    invoke-virtual {v1, v3}, Ljava/lang/String;->charAt(I)C\n"
            "    move-result v6\n\n"
            "    const/16 v8, 0x30\n"
            "    if-lt v6, v8, :cond_return\n\n"
            "    const/16 v8, 0x39\n"
            "    if-gt v6, v8, :cond_return\n\n"
            "    new-instance v4, Landroid/text/SpannableString;\n"
            "    invoke-direct {v4, v1}, Landroid/text/SpannableString;-><init>(Ljava/lang/CharSequence;)V\n\n"
            "    new-instance v7, Landroid/text/style/ForegroundColorSpan;\n"
            "    const v8, -0x10000\n"
            "    invoke-direct {v7, v8}, Landroid/text/style/ForegroundColorSpan;-><init>(I)V\n\n"
            "    add-int/lit8 v8, v3, 0x1\n"
            "    const/16 v6, 0x21\n\n"
            "    invoke-interface {v4, v7, v3, v8, v6}, Landroid/text/Spannable;->setSpan(Ljava/lang/Object;III)V\n\n"
            "    invoke-virtual {p0, v4}, Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V\n\n"
            "    :cond_return\n"
            "    return-void\n"
            ".end method"
        )

        invoke_line = "    invoke-virtual {p0}, Lcom/android/systemui/statusbar/views/MiuiClock;->applyRedHourOne()V"

        def inject_in_method_body(body: str):
            body = re.sub(
                r"\r?\n[ \t]*invoke-virtual \{p0\}, Lcom/android/systemui/statusbar/views/MiuiClock;->applyRedHourOne\(\)V\r?\n",
                "\n",
                body,
            )
            lines = body.splitlines(True)
            out = []
            added = 0
            for ln in lines:
                if ln.strip() == "return-void":
                    prev_non_empty = ""
                    for p in range(len(out) - 1, -1, -1):
                        if out[p].strip():
                            prev_non_empty = out[p].strip()
                            break
                    if prev_non_empty != invoke_line.strip():
                        out.append(invoke_line + "\n\n")
                        added += 1
                out.append(ln)
            return "".join(out), added

        for tgt in targets:
            content = tgt.read_text(encoding="utf-8", errors="ignore")
            modified = False
            details = []

            if ".method public final applyRedHourOne()V" not in content:
                content = content.rstrip() + "\n\n" + apply_red_hour_one_block + "\n"
                modified = True
                details.append("applyRedHourOne() adicionado")

            ut_pattern = re.compile(
                r"(^[ \t]*\.method public final updateTime\(\)V\b[^\r\n]*\r?\n)(.*?)(^[ \t]*\.end method\b)",
                flags=re.MULTILINE | re.DOTALL,
            )
            ut_match = ut_pattern.search(content)
            if ut_match:
                new_body, ut_added = inject_in_method_body(ut_match.group(2))
                if ut_added > 0:
                    content = content[: ut_match.start(2)] + new_body + content[ut_match.end(2) :]
                    modified = True
                    details.append(f"updateTime() atualizado ({ut_added})")

            tint_pattern = re.compile(
                r"(^[ \t]*\.method[^\r\n]*updateLightDarkTint\$2\b[^\r\n]*\r?\n)(.*?)(^[ \t]*\.end method\b)",
                flags=re.MULTILINE | re.DOTALL,
            )
            tint_match = tint_pattern.search(content)
            if tint_match:
                new_body, tint_added = inject_in_method_body(tint_match.group(2))
                if tint_added > 0:
                    content = content[: tint_match.start(2)] + new_body + content[tint_match.end(2) :]
                    modified = True
                    details.append(f"updateLightDarkTint$2() atualizado ({tint_added})")

            if modified:
                tgt.write_text(content, encoding="utf-8")
                self._record_patch(tgt.name, ", ".join(details))
            else:
                self._record_skip(tgt.name, "blocos alvo nao encontrados em MiuiClock.smali")

    def _apply_fps_props_patch(self):
        fw = self.current_dir / "framework_unpacked"
        if not fw.exists():
            self._record_skip("framework.jar", "framework_unpacked nao encontrado")
            return

        src_smali = self._find_fps_smali()
        if src_smali is None:
            self._record_skip("Phone_GamesPropsUtils.smali", "arquivo fonte nao encontrado")
            return

        existing_smali = self._list_smali_dirs(fw)
        target_smali_root = fw / "smali_classes6"
        if not target_smali_root.exists():
            if existing_smali:
                target_smali_root = existing_smali[-1]
            else:
                target_smali_root.mkdir(parents=True, exist_ok=True)

        dest_dir = target_smali_root / "com" / "android" / "internal" / "util" / "bg"
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_smali = dest_dir / "GamesPropsUtils.smali"

        content = src_smali.read_text(encoding="utf-8", errors="ignore")
        content = content.replace(
            "Lcom/android/internal/util/bg/Phone_GamesPropsUtils;",
            "Lcom/android/internal/util/bg/GamesPropsUtils;",
        )
        dest_smali.write_text(content, encoding="utf-8")
        self._record_patch(
            "GamesPropsUtils.smali",
            f"importado de {src_smali.name} para {target_smali_root.name}/com/android/internal/util/bg/",
        )

        activity_threads = sorted(fw.rglob("ActivityThread.smali"))
        if not activity_threads:
            self._record_skip("ActivityThread.smali", "nao encontrado em framework_unpacked")
            return

        create_ctx_line = (
            "invoke-static {v1, v0}, Landroid/app/ContextImpl;->createAppContext("
            "Landroid/app/ActivityThread;Landroid/app/LoadedApk;)Landroid/app/ContextImpl;"
        )

        for at in activity_threads:
            lines = at.read_text(encoding="utf-8", errors="ignore").splitlines(True)
            out = []
            changed = 0
            i = 0

            while i < len(lines):
                line = lines[i]
                out.append(line)

                if line.strip() == create_ctx_line:
                    j = i + 1
                    blanks = []
                    while j < len(lines) and lines[j].strip() == "":
                        blanks.append(lines[j])
                        j += 1

                    if j < len(lines) and lines[j].strip().startswith("move-result-object "):
                        reg = lines[j].strip().split()[-1]
                        set_props_line = (
                            f"invoke-static {{{reg}}}, Lcom/android/internal/util/bg/GamesPropsUtils;->setProps(Landroid/content/Context;)V"
                        )
                        out.extend(blanks)
                        out.append(lines[j])

                        k = j + 1
                        while k < len(lines) and lines[k].strip() == "":
                            k += 1

                        already_present = k < len(lines) and lines[k].strip() == set_props_line
                        if not already_present:
                            out.append("\n")
                            out.append(f"    {set_props_line}\n")
                            changed += 1

                        i = j + 1
                        continue

                i += 1

            if changed > 0:
                at.write_text("".join(out), encoding="utf-8")
                self._record_patch(at.name, f"GamesPropsUtils.setProps injetado ({changed} ocorrencia(s))")
            else:
                self._record_skip(at.name, "sequencia createAppContext + move-result-object nao encontrada")

    def _apply_android_system_fix(self):
        sv = self.current_dir / "services_unpacked"
        if not sv.exists():
            self._record_skip("ActivityTaskManagerService$LocalService.smali", "services_unpacked nao encontrado")
            return

        targets = sorted(sv.rglob("ActivityTaskManagerService$LocalService.smali"))
        if not targets:
            self._record_skip("ActivityTaskManagerService$LocalService.smali", "nao encontrado em services.jar")
            return

        target_call = "Landroid/os/Build;->isBuildConsistent()Z"

        for tgt in targets:
            lines = tgt.read_text(encoding="utf-8", errors="ignore").splitlines(True)
            out = []
            changed = 0
            i = 0

            while i < len(lines):
                line = lines[i]
                out.append(line)

                if target_call in line.strip():
                    j = i + 1
                    while j < len(lines) and lines[j].strip() == "":
                        out.append(lines[j])
                        j += 1

                    if j < len(lines):
                        move_line = lines[j]
                        move_stripped = move_line.strip()
                        if move_stripped.startswith("move-result"):
                            parts = move_stripped.split()
                            reg = parts[1] if len(parts) >= 2 else "v2"
                            out.append(move_line)

                            k = j + 1
                            next_non_empty = None
                            while k < len(lines):
                                if lines[k].strip() != "":
                                    next_non_empty = lines[k].strip()
                                    break
                                k += 1

                            expected_const = f"const/4 {reg}, 0x1"
                            if next_non_empty != expected_const:
                                if k < len(lines) and lines[k].strip() == "":
                                    out.append("\n")
                                out.append(f"    {expected_const}\n")
                                changed += 1

                            i = j + 1
                            continue

                i += 1

            if changed > 0:
                tgt.write_text("".join(out), encoding="utf-8")
                self._record_patch(tgt.name, f"isBuildConsistent ajustado ({changed} ocorrencia(s))")
            else:
                self._record_skip(tgt.name, "padrao isBuildConsistent nao alterado")

    def _apply_dsv_a16(self):
        def find_one(roots, filename: str):
            for root in roots:
                if not root.exists():
                    continue
                for pth in root.rglob(filename):
                    if pth.is_file():
                        return pth
            return None

        def patch_packageparser(smali_roots):
            tgt = find_one(smali_roots, "PackageParser.smali")
            if not tgt:
                self._record_skip("PackageParser.smali", "nao encontrado")
                return
            lines = tgt.read_text(encoding="utf-8", errors="ignore").splitlines(True)
            out, in_collect, in_common, changed = [], False, False, 0
            for line in lines:
                s = line.strip()
                if s.startswith(".method") and "collectCertificates(" in s and s.endswith("Z)V"):
                    in_collect = True
                elif in_collect and s.startswith(".end method"):
                    in_collect = False
                if in_collect and "if-eqz p2" in s:
                    out.append("    const/4 v1, 0x1\n")
                    changed += 1

                if s.startswith(".method") and "parseBaseApkCommon(" in s:
                    in_common = True
                elif in_common and s.startswith(".end method"):
                    in_common = False
                if in_common and "if-nez v14" in s:
                    out.append("    const/4 v14, 0x1\n")
                    changed += 1
                out.append(line)

            if changed:
                tgt.write_text("".join(out), encoding="utf-8")
                self._record_patch(tgt.name, f"{changed} desvio(s) ajustado(s)")
            else:
                self._record_skip(tgt.name)

            tgt2 = find_one(smali_roots, "PackageParser$PackageParserException.smali")
            if tgt2:
                lines = tgt2.read_text(encoding="utf-8", errors="ignore").splitlines(True)
                out, changed2 = [], 0
                for line in lines:
                    out.append(line)
                    if "iput p1, p0, Landroid/content/pm/PackageParser$PackageParserException;->error:I" in line:
                        out.append("    const/4 p1, 0x0\n")
                        changed2 += 1
                if changed2:
                    tgt2.write_text("".join(out), encoding="utf-8")
                    self._record_patch(tgt2.name, f"{changed2} erro(s) zerado(s)")
                else:
                    self._record_skip(tgt2.name)

            for fn in ("PackageParser$SigningDetails.smali", "SigningDetails.smali"):
                tgt3 = find_one(smali_roots, fn)
                if not tgt3:
                    continue
                txt = tgt3.read_text(encoding="utf-8", errors="ignore")
                orig = txt
                txt = re.sub(
                    r"(\.method[^\n]*checkCapability[^\n]*\n)(.*?)(\.end method)",
                    r"\1    .registers 3\n    const/4 p0, 0x1\n    return p0\n\3",
                    txt,
                    flags=re.DOTALL,
                )
                txt = re.sub(
                    r"(\.method[^\n]*hasAncestorOrSelf[^\n]*\n)(.*?)(\.end method)",
                    r"\1    .registers 2\n    const/4 p0, 0x1\n    return p0\n\3",
                    txt,
                    flags=re.DOTALL,
                )
                if txt != orig:
                    tgt3.write_text(txt, encoding="utf-8")
                    self._record_patch(tgt3.name, "capabilities ajustadas")
                else:
                    self._record_skip(tgt3.name)

        def patch_v2_verifier(smali_roots):
            tgt = find_one(smali_roots, "ApkSignatureSchemeV2Verifier.smali")
            if not tgt:
                self._record_skip("ApkSignatureSchemeV2Verifier.smali", "nao encontrado")
                return
            lines = tgt.read_text(encoding="utf-8", errors="ignore").splitlines(True)
            out, in_m, idxs = [], False, []
            for line in lines:
                s = line.strip()
                if s.startswith(".method") and "verifySigner(Ljava/nio/ByteBuffer;Ljava/util/Map;Ljava/security/cert/CertificateFactory;)" in s:
                    in_m = True
                elif in_m and s.startswith(".end method"):
                    in_m = False
                if in_m and s == "move-result v0":
                    idxs.append(len(out))
                out.append(line)
            if idxs:
                out[idxs[-1]] = "    const/4 v0, 0x1\n"
                tgt.write_text("".join(out), encoding="utf-8")
                self._record_patch(tgt.name, "signer v2 forcado")
            else:
                self._record_skip(tgt.name)

        def patch_v3_verifier(smali_roots):
            tgt = find_one(smali_roots, "ApkSignatureSchemeV3Verifier.smali")
            if not tgt:
                self._record_skip("ApkSignatureSchemeV3Verifier.smali", "nao encontrado")
                return
            lines = tgt.read_text(encoding="utf-8", errors="ignore").splitlines(True)
            out, in_m, changed = [], False, False
            for line in lines:
                s = line.strip()
                if s.startswith(".method") and "verifySigner(Ljava/nio/ByteBuffer;Ljava/util/Map;Ljava/security/cert/CertificateFactory;)" in s:
                    in_m = True
                elif in_m and s.startswith(".end method"):
                    in_m = False
                if in_m and s == "move-result v0":
                    k = len(out) - 1
                    while k >= 0 and out[k].strip() == "":
                        k -= 1
                    if k >= 0 and out[k].strip() == "invoke-static {v9, v3}, Ljava/security/MessageDigest;->isEqual([B[B)Z":
                        out.append("    const/4 v0, 0x1\n")
                        changed = True
                        continue
                out.append(line)
            if changed:
                tgt.write_text("".join(out), encoding="utf-8")
                self._record_patch(tgt.name, "signer v3 forcado")
            else:
                self._record_skip(tgt.name)

        def patch_apksignatureverifier(smali_roots):
            tgt = find_one(smali_roots, "ApkSignatureVerifier.smali")
            if not tgt:
                self._record_skip("ApkSignatureVerifier.smali", "nao encontrado")
                return
            lines = tgt.read_text(encoding="utf-8", errors="ignore").splitlines(True)
            out, in_m, changed = [], False, False
            for line in lines:
                s = line.strip()
                if s.startswith(".method") and "getMinimumSignatureSchemeVersionForTargetSdk" in s:
                    in_m = True
                    out.append(line)
                    out.append("    .registers 1\n")
                    out.append("    const/4 v0, 0x0\n")
                    out.append("    return v0\n")
                    changed = True
                    continue
                elif in_m and s.startswith(".end method"):
                    out.append(line)
                    in_m = False
                    continue
                elif in_m:
                    continue
                if "invoke-static {p0, p1, p3}, Landroid/util/apk/ApkSignatureVerifier;->verifyV1Signature(" in s:
                    out.append("    const p3, 0x0\n")
                    changed = True
                out.append(line)
            if changed:
                tgt.write_text("".join(out), encoding="utf-8")
                self._record_patch(tgt.name, "min scheme e v1 ajustados")
            else:
                self._record_skip(tgt.name)

        def patch_apksigningblockutils(smali_roots):
            tgt = find_one(smali_roots, "ApkSigningBlockUtils.smali")
            if not tgt:
                self._record_skip("ApkSigningBlockUtils.smali", "nao encontrado")
                return
            lines = tgt.read_text(encoding="utf-8", errors="ignore").splitlines(True)
            out, in_m, changed = [], False, False
            for line in lines:
                s = line.strip()
                if s.startswith(".method") and "verifyIntegrityFor1MbChunkBasedAlgorithm" in s:
                    in_m = True
                elif in_m and s.startswith(".end method"):
                    in_m = False
                if in_m and s == "move-result v7":
                    out.append("    const/4 v7, 0x1\n")
                    changed = True
                    continue
                out.append(line)
            if changed:
                tgt.write_text("".join(out), encoding="utf-8")
                self._record_patch(tgt.name, "integridade 1Mb ajustada")
            else:
                self._record_skip(tgt.name)

        def patch_strictjar(smali_roots):
            v = find_one(smali_roots, "StrictJarVerifier.smali")
            if v:
                lines = v.read_text(encoding="utf-8", errors="ignore").splitlines(True)
                out, in_m, changed = [], False, False
                for line in lines:
                    s = line.strip()
                    if s.startswith(".method") and "verifyMessageDigest" in s:
                        in_m = True
                        out.append(line)
                        out.append("    .registers 2\n")
                        out.append("    const/4 v0, 0x1\n")
                        out.append("    return v0\n")
                        changed = True
                        continue
                    if in_m and s.startswith(".end method"):
                        out.append(line)
                        in_m = False
                        continue
                    if in_m:
                        continue
                    out.append(line)
                if changed:
                    v.write_text("".join(out), encoding="utf-8")
                    self._record_patch(v.name, "digest liberado")
                else:
                    self._record_skip(v.name)

            f = find_one(smali_roots, "StrictJarFile.smali")
            if f:
                lines = f.read_text(encoding="utf-8", errors="ignore").splitlines(True)
                out, in_m, changed = [], False, 0
                for line in lines:
                    s = line.strip()
                    if s.startswith(".method") and "<init>(Ljava/lang/String;Ljava/io/FileDescriptor;ZZ)V" in s:
                        in_m = True
                    elif in_m and s.startswith(".end method"):
                        in_m = False
                    if in_m and (s == "if-eqz v6, :cond_56" or s == ":cond_56"):
                        changed += 1
                        continue
                    out.append(line)
                if changed:
                    f.write_text("".join(out), encoding="utf-8")
                    self._record_patch(f.name, f"{changed} linha(s) removida(s)")
                else:
                    self._record_skip(f.name)

            parsing_file = find_one(smali_roots, "ParsingPackageUtils.smali")
            if parsing_file:
                lines = parsing_file.read_text(encoding="utf-8", errors="ignore").splitlines(True)
                out, in_method, in_parseSharedUser, found_if_eqz, changed = [], False, False, False, False
                for line in lines:
                    s = line.strip()
                    if s.startswith(".method") and "parseSharedUser" in s:
                        in_method = True
                        in_parseSharedUser = True
                        out.append(line)
                        continue
                    if in_method and s.startswith(".end method"):
                        in_method = False
                        in_parseSharedUser = False
                        found_if_eqz = False
                        out.append(line)
                        continue
                    if in_parseSharedUser and s == "if-eqz v4" and not found_if_eqz:
                        found_if_eqz = True
                        changed = True
                        out.append("    const/4 v4, 0x0\n")
                        out.append(line)
                        continue
                    out.append(line)
                if changed:
                    parsing_file.write_text("".join(out), encoding="utf-8")
                    self._record_patch(parsing_file.name, "parseSharedUser ajustado")
                else:
                    self._record_skip(parsing_file.name)

        def patch_services(smali_roots):
            f1 = find_one(smali_roots, "PackageManagerServiceUtils.smali")
            if f1:
                lines = f1.read_text(encoding="utf-8", errors="ignore").splitlines(True)
                out, in_m, changed = [], False, False
                for ln in lines:
                    s = ln.strip()
                    if s.startswith(".method") and "checkDowngrade" in s:
                        in_m = True
                        out.append(ln)
                        out.append("    .locals 0\n    return-void\n")
                        changed = True
                        continue
                    if in_m and s.startswith(".end method"):
                        out.append(ln)
                        in_m = False
                        continue
                    if in_m:
                        continue
                    out.append(ln)
                if changed:
                    f1.write_text("".join(out), encoding="utf-8")
                    self._record_patch(f1.name, "checkDowngrade neutralizado")
                else:
                    self._record_skip(f1.name)

            f2 = find_one(smali_roots, "KeySetManagerService.smali")
            if f2:
                lines = f2.read_text(encoding="utf-8", errors="ignore").splitlines(True)
                out, in_m, changed = [], False, False
                for ln in lines:
                    s = ln.strip()
                    if s.startswith(".method") and "shouldCheckUpgradeKeySetLocked" in s:
                        in_m = True
                        out.append(ln)
                        out.append("    .locals 1\n    const/4 v0, 0x0\n    return v0\n")
                        changed = True
                        continue
                    if in_m and s.startswith(".end method"):
                        out.append(ln)
                        in_m = False
                        continue
                    if in_m:
                        continue
                    out.append(ln)
                if changed:
                    f2.write_text("".join(out), encoding="utf-8")
                    self._record_patch(f2.name, "shouldCheckUpgradeKeySetLocked -> false")
                else:
                    self._record_skip(f2.name)

            f3 = find_one(smali_roots, "InstallPackageHelper.smali")
            if f3:
                lines = f3.read_text(encoding="utf-8", errors="ignore").splitlines(True)
                out, changed = [], 0
                i = 0
                while i < len(lines):
                    ln = lines[i]
                    s = ln.strip()
                    if "if-eqz v12" in s:
                        j = i + 1
                        while j < len(lines) and lines[j].strip() == "":
                            j += 1
                        if j < len(lines) and lines[j].strip() == "invoke-interface {p1}, Lcom/android/server/pm/pkg/AndroidPackage;->isLeavingSharedUser()Z":
                            out.append("    const/4 v0, 0x1\n")
                            changed += 1
                    out.append(ln)
                    i += 1
                if changed:
                    f3.write_text("".join(out), encoding="utf-8")
                    self._record_patch(f3.name, f"{changed} checagem(ns) ajustada(s)")
                else:
                    self._record_skip(f3.name)

            f4 = find_one(smali_roots, "ReconcilePackageUtils.smali")
            if f4:
                txt = f4.read_text(encoding="utf-8", errors="ignore")
                new = txt.replace("const/4 v0, 0x0", "const/4 v0, 0x1", 1)
                if new != txt:
                    f4.write_text(new, encoding="utf-8")
                    self._record_patch(f4.name, "reconcile ajustado")
                else:
                    self._record_skip(f4.name)

        def patch_miui_pms_impl(smali_roots):
            f = find_one(smali_roots, "PackageManagerServiceImpl.smali")
            if not f:
                self._record_skip("PackageManagerServiceImpl.smali", "miui nao encontrado")
                return
            lines = f.read_text(encoding="utf-8", errors="ignore").splitlines(True)
            out, in_m, changed = [], False, False
            for ln in lines:
                s = ln.strip()
                if s.startswith(".method") and "verifyIsolationViolation" in s:
                    in_m = True
                    out.append(ln)
                    out.append("    .registers 3\n    return-void\n")
                    changed = True
                    continue
                if s.startswith(".method") and "canBeUpdate(" in s:
                    in_m = True
                    out.append(ln)
                    out.append("    .registers 2\n    return-void\n")
                    changed = True
                    continue
                if in_m and s.startswith(".end method"):
                    out.append(ln)
                    in_m = False
                    continue
                if in_m:
                    continue
                out.append(ln)
            if changed:
                f.write_text("".join(out), encoding="utf-8")
                self._record_patch(f.name, "bloqueios MIUI neutralizados")
            else:
                self._record_skip(f.name)

        fw = self.current_dir / "framework_unpacked"
        sv = self.current_dir / "services_unpacked"
        mi = self.current_dir / "miui_services_unpacked"

        fw_smali = self._list_smali_dirs(fw)
        sv_smali = self._list_smali_dirs(sv)
        mi_smali = self._list_smali_dirs(mi)

        if fw_smali:
            patch_packageparser(fw_smali)
            patch_v2_verifier(fw_smali)
            patch_v3_verifier(fw_smali)
            patch_apksignatureverifier(fw_smali)
            patch_apksigningblockutils(fw_smali)
            patch_strictjar(fw_smali)
        if sv_smali:
            patch_services(sv_smali)
        if mi_smali:
            patch_miui_pms_impl(mi_smali)

    def _apply_fix_notif_delay(self):
        def find_all(roots, filename: str, path_contains: str = ""):
            found = []
            for root in roots:
                if not root or not root.exists():
                    continue
                for pth in sorted(root.rglob(filename)):
                    if pth.is_file():
                        norm = str(pth).replace("\\", "/")
                        if not path_contains or path_contains in norm:
                            found.append(pth)
            return found

        pk = self.current_dir / "powerkeeper_unpacked"
        pk_smali = self._list_smali_dirs(pk) if pk.exists() else []
        if not pk_smali:
            self._record_skip("GmsObserver.smali", "powerkeeper_unpacked ou smali nao encontrado")
        else:
            gms_targets = find_all(pk_smali, "GmsObserver.smali")
            if not gms_targets:
                self._record_skip("GmsObserver.smali", "nao encontrado em PowerKeeper.apk")
            else:
                method_re = re.compile(
                    r"(^[ \t]*\.method[^\r\n]*\bnotifyFrameworkGmsNetworkChanged\(Z\)V\b[^\r\n]*\r?\n)(.*?)(^[ \t]*\.end method\b)",
                    flags=re.MULTILINE | re.DOTALL,
                )
                pair_re = re.compile(
                    r"([ \t]*)const/4\s+v0,\s*0x1\s*\r?\n(?:[ \t]*\r?\n)*([ \t]*)xor-int/2addr\s+p1,\s*v0",
                )
                for tgt in gms_targets:
                    txt = tgt.read_text(encoding="utf-8", errors="ignore")
                    m = method_re.search(txt)
                    if not m:
                        self._record_skip(tgt.name, "metodo notifyFrameworkGmsNetworkChanged(Z)V nao encontrado")
                        continue
                    body = m.group(2)
                    new_body, cnt = pair_re.subn(
                        lambda mo: f"{mo.group(1)}const/4 p1, 0x0\n\n{mo.group(1)}const/4 v0, 0x1",
                        body,
                    )
                    if cnt > 0:
                        new_txt = txt[: m.start(2)] + new_body + txt[m.end(2) :]
                        tgt.write_text(new_txt, encoding="utf-8")
                        self._record_patch(tgt.name, f"notifyFrameworkGmsNetworkChanged ajustado ({cnt})")
                    else:
                        self._record_skip(tgt.name, "sequencia const/4 v0, 0x1 + xor-int/2addr p1, v0 nao encontrada")

        mi = self.current_dir / "miui_services_unpacked"
        mi_smali = self._list_smali_dirs(mi) if mi.exists() else []
        if not mi_smali:
            self._record_skip("miui-services.jar", "miui_services_unpacked ou smali nao encontrado")
        else:
            def inject_after_lines(content: str, targets):
                total_added = 0
                for sget_line, insert_line in targets:
                    pat = re.compile(
                        r"(^[ \t]*" + re.escape(sget_line) + r"[ \t]*\r?\n)"
                        r"((?:[ \t]*\r?\n)*)"
                        r"(^[ \t]*[^\r\n]*)",
                        flags=re.MULTILINE,
                    )

                    def repl(mo, ins=insert_line):
                        nonlocal total_added
                        head = mo.group(1)
                        gap = mo.group(2)
                        tail = mo.group(3)
                        if ins.strip() in gap or tail.strip() == ins.strip():
                            return mo.group(0)
                        total_added += 1
                        indent_m = re.match(r"^([ \t]*)", head)
                        indent = indent_m.group(1) if indent_m else "    "
                        return f"{head}\n{indent}{ins}\n\n{tail}"

                    content = pat.sub(repl, content)
                return content, total_added

            def inject_between_pairs(content: str, pairs):
                total_added = 0
                for sget_line, next_line, insert_line in pairs:
                    pat = re.compile(
                        r"(^[ \t]*" + re.escape(sget_line) + r"[ \t]*\r?\n)"
                        r"((?:[ \t]*\r?\n)*)"
                        r"(^[ \t]*" + re.escape(next_line) + r"[ \t]*)",
                        flags=re.MULTILINE,
                    )

                    def repl(mo, ins=insert_line):
                        nonlocal total_added
                        head = mo.group(1)
                        gap = mo.group(2)
                        tail = mo.group(3)
                        if ins.strip() in gap or ins.strip() in tail:
                            return mo.group(0)
                        total_added += 1
                        indent_m = re.match(r"^([ \t]*)", tail)
                        indent = indent_m.group(1) if indent_m else "    "
                        sep = gap if gap else "\n\n"
                        return f"{head}{sep}{indent}{ins}\n\n{tail}"

                    content = pat.sub(repl, content)
                return content, total_added

            bq_targets = find_all(mi_smali, "BroadcastQueueModernStubImpl.smali")
            if not bq_targets:
                self._record_skip("BroadcastQueueModernStubImpl.smali", "nao encontrado em miui-services.jar")
            else:
                bq_pairs = [
                    ("sget-boolean v0, Lmiui/os/Build;->IS_INTERNATIONAL_BUILD:Z", "const/4 v1, 0x0", "const/4 v0, 0x1"),
                    ("sget-boolean v0, Lmiui/os/Build;->IS_INTERNATIONAL_BUILD:Z", "if-nez v0, :cond_30", "const/4 v0, 0x1"),
                    ("sget-boolean v2, Lmiui/os/Build;->IS_INTERNATIONAL_BUILD:Z", "if-eqz v2, :cond_37", "const/4 v2, 0x1"),
                    ("sget-boolean v0, Lmiui/os/Build;->IS_INTERNATIONAL_BUILD:Z", "if-nez v0, :cond_161", "const/4 v0, 0x1"),
                ]
                for tgt in bq_targets:
                    txt = tgt.read_text(encoding="utf-8", errors="ignore")
                    new_txt, cnt = inject_between_pairs(txt, bq_pairs)
                    if cnt > 0:
                        tgt.write_text(new_txt, encoding="utf-8")
                        self._record_patch(tgt.name, f"{cnt} condicao(oes) IS_INTERNATIONAL_BUILD ajustada(s)")
                    else:
                        self._record_skip(tgt.name, "nenhum padrao IS_INTERNATIONAL_BUILD correspondente")

            pm_targets = find_all(mi_smali, "ProcessManagerService.smali")
            if not pm_targets:
                self._record_skip("ProcessManagerService.smali", "nao encontrado em miui-services.jar")
            else:
                pm_pairs = [
                    ("sget-boolean v0, Lmiui/os/Build;->IS_INTERNATIONAL_BUILD:Z", "const/4 v2, 0x0", "const/4 v0, 0x1"),
                ]
                for tgt in pm_targets:
                    txt = tgt.read_text(encoding="utf-8", errors="ignore")
                    new_txt, cnt = inject_between_pairs(txt, pm_pairs)
                    if cnt > 0:
                        tgt.write_text(new_txt, encoding="utf-8")
                        self._record_patch(tgt.name, f"{cnt} condicao(oes) IS_INTERNATIONAL_BUILD ajustada(s)")
                    else:
                        self._record_skip(tgt.name, "nenhum padrao IS_INTERNATIONAL_BUILD correspondente")

            ps_targets = find_all(mi_smali, "ProcessSceneCleaner.smali")
            if not ps_targets:
                self._record_skip("ProcessSceneCleaner.smali", "nao encontrado em miui-services.jar")
            else:
                ps_targets_map = [
                    ("sget-boolean v4, Lmiui/os/Build;->IS_INTERNATIONAL_BUILD:Z", "const/4 v4, 0x1"),
                    ("sget-boolean v2, Lmiui/os/Build;->IS_INTERNATIONAL_BUILD:Z", "const/4 v2, 0x1"),
                ]
                for tgt in ps_targets:
                    txt = tgt.read_text(encoding="utf-8", errors="ignore")
                    new_txt, cnt = inject_after_lines(txt, ps_targets_map)
                    if cnt > 0:
                        tgt.write_text(new_txt, encoding="utf-8")
                        self._record_patch(tgt.name, f"{cnt} condicao(oes) IS_INTERNATIONAL_BUILD ajustada(s)")
                    else:
                        self._record_skip(tgt.name, "nenhum padrao IS_INTERNATIONAL_BUILD correspondente")

        sysui = self.current_dir / "miui_systemui_unpacked"
        sysui_smali = self._list_smali_dirs(sysui) if sysui.exists() else []
        if not sysui_smali:
            self._record_skip("MiuiSystemUI.apk", "miui_systemui_unpacked ou smali nao encontrado")
        else:
            nu_targets = find_all(sysui_smali, "NotificationUtil.smali")
            if not nu_targets:
                self._record_skip("NotificationUtil.smali", "nao encontrado em MiuiSystemUI.apk")
            else:
                empty_sum_re = re.compile(
                    r"(^[ \t]*\.method[^\r\n]*\bisEmptySummary\(Lcom/android/systemui/statusbar/notification/collection/NotificationEntry;\)Z[^\r\n]*\r?\n)(.*?)(^[ \t]*\.end method\b)",
                    flags=re.MULTILINE | re.DOTALL,
                )
                target_v4 = re.compile(
                    r"^[ \t]*sget-boolean\s+v4,\s*Lcom/miui/utils/configs/MiuiConfigs;->IS_INTERNATIONAL_BUILD:Z[ \t]*$",
                    flags=re.MULTILINE,
                )
                for tgt in nu_targets:
                    txt = tgt.read_text(encoding="utf-8", errors="ignore")
                    m = empty_sum_re.search(txt)
                    if not m:
                        self._record_skip(tgt.name, "metodo isEmptySummary nao encontrado")
                        continue
                    body = m.group(2)
                    new_body, cnt = target_v4.subn("    const/4 v4, 0x1", body)
                    if cnt > 0:
                        new_txt = txt[: m.start(2)] + new_body + txt[m.end(2) :]
                        tgt.write_text(new_txt, encoding="utf-8")
                        self._record_patch(tgt.name, f"isEmptySummary IS_INTERNATIONAL_BUILD -> const/4 v4, 0x1 ({cnt})")
                    else:
                        self._record_skip(tgt.name, "sget-boolean v4, MiuiConfigs;->IS_INTERNATIONAL_BUILD nao encontrado em isEmptySummary")

            nsm_targets = find_all(sysui_smali, "NotificationSettingsManager.smali", "com/miui/systemui/notification/")
            if not nsm_targets:
                nsm_targets = find_all(sysui_smali, "NotificationSettingsManager.smali")
            if not nsm_targets:
                self._record_skip("NotificationSettingsManager.smali", "nao encontrado em MiuiSystemUI.apk")
            else:
                target_v0 = re.compile(
                    r"^[ \t]*sget-boolean\s+v0,\s*Lcom/miui/utils/configs/MiuiConfigs;->IS_INTERNATIONAL_BUILD:Z[ \t]*$",
                    flags=re.MULTILINE,
                )
                for tgt in nsm_targets:
                    txt = tgt.read_text(encoding="utf-8", errors="ignore")
                    new_txt, cnt = target_v0.subn("    const/4 v0, 0x1", txt)
                    if cnt > 0:
                        tgt.write_text(new_txt, encoding="utf-8")
                        self._record_patch(tgt.name, f"IS_INTERNATIONAL_BUILD -> const/4 v0, 0x1 ({cnt})")
                    else:
                        self._record_skip(tgt.name, "sget-boolean v0, MiuiConfigs;->IS_INTERNATIONAL_BUILD nao encontrado")

    def apply_selected_patch(self):
        if self.mode == "sysfix":
            print(f"\nAplicando Correcao Internal Error Android System (API {self.api_level})...")
        elif self.mode == "fpsprops":
            print(f"\nAplicando Spoof Games unlock Graficos e FPS (API {self.api_level})...")
        elif self.mode == "devicelevel":
            print(f"\nAplicando Unlock DeviceLevel (v:1,c:3,g:3) (API {self.api_level})...")
        elif self.mode == "oneplus_clock":
            print(f"\nAplicando Adicionar Clock OnePlus em MiuiSystemUI.apk (API {self.api_level})...")
        elif self.mode == "fix_notif_delay":
            print(f"\nAplicando Fix Delay Notificações (PowerKeeper / miui-services / MiuiSystemUI)...")
        else:
            print(f"\nAplicando DSV (Android {self.android_version} / API {self.api_level})...")

        self.patch_report = {
            "mode": self.mode,
            "android_version": self.android_version,
            "api_level": self.api_level,
            "input_dir": str(self.input_dir),
            "output_dir": str(self.output_dir),
            "patched_files": [],
            "skipped_files": [],
            "warnings": [],
        }

        if self.mode == "sysfix":
            self._apply_android_system_fix()
        elif self.mode == "fpsprops":
            self._apply_fps_props_patch()
        elif self.mode == "devicelevel":
            self._apply_device_level_patch()
        elif self.mode == "oneplus_clock":
            self._apply_oneplus_clock_patch()
        elif self.mode == "fix_notif_delay":
            self._apply_fix_notif_delay()
        else:
            self._apply_dsv_a16()

        report_path = self.output_dir / self.report_name
        report_path.write_text(json.dumps(self.patch_report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Relatorio salvo em: {report_path}")

    def _run_smali(self, dir_path: Path, output_path: Path):
        cmd = [
            "java",
            self.java_mem_flag,
            "-jar",
            str(self.smali_jar),
            "a",
            str(dir_path),
            "-o",
            str(output_path),
            "--api",
            str(self.smali_api_level),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        return res.returncode == 0, res.stderr or res.stdout or ""

    def repack_all_classes(self) -> bool:
        print(f"\nRecompilando classes DEX (Android {self.android_version})")

        jar_order = [
            ("framework.jar", "framework_unpacked"),
            ("services.jar", "services_unpacked"),
            ("miui-services.jar", "miui_services_unpacked"),
            ("MiuiBooster.jar", "miui_booster_unpacked"),
            ("MiuiSystemUI.apk", "miui_systemui_unpacked"),
            ("PowerKeeper.apk", "powerkeeper_unpacked"),
        ]

        overall_ok = True
        for jar_name, folder_name in jar_order:
            if jar_name not in self.target_jars:
                continue
            base_dir = self.current_dir / folder_name
            if not base_dir.exists():
                continue

            unpacked_dirs = self._list_smali_dirs(base_dir)
            if not unpacked_dirs:
                continue

            print(f"\n  Recompilando DEX de {jar_name}...")
            max_workers = min(4, len(unpacked_dirs))
            has_error = False
            with ThreadPoolExecutor(max_workers=max_workers) as pool:
                futures = {}
                for dir_path in unpacked_dirs:
                    output_file = dir_path.name.replace("smali_", "") + ".dex"
                    output_path = dir_path.parent / output_file
                    futures[pool.submit(self._run_smali, dir_path, output_path)] = (dir_path, output_file)

                for fut in as_completed(futures):
                    dir_path, output_file = futures[fut]
                    ok, err = fut.result()
                    if ok:
                        shutil.rmtree(dir_path, ignore_errors=True)
                    else:
                        has_error = True
                        overall_ok = False
                        err_clean = err.strip().splitlines()[0] if err.strip() else "falha no smali"
                        print(f"    [ERRO] {jar_name}: erro em {dir_path.name}: {err_clean}")

            if not has_error:
                print(f"    [OK] {jar_name}: classes compiladas")

        return overall_ok

    @staticmethod
    def _write_aligned_zip_entry(zipf: zipfile.ZipFile, full_path: str, arcname: str, compress_type: int):
        info = zipfile.ZipInfo(filename=arcname)
        info.compress_type = compress_type
        if compress_type == zipfile.ZIP_STORED:
            extra_len = len(info.extra) if info.extra else 0
            next_data_offset = zipf.fp.tell() + 30 + len(arcname.encode("utf-8")) + extra_len
            pad_len = (4 - (next_data_offset % 4)) % 4
            if pad_len:
                info.extra = (info.extra or b"") + (b"\x00" * pad_len)
        with open(full_path, "rb") as src_f:
            zipf.writestr(info, src_f.read(), compress_type=compress_type)

    def repack_all_jar_files(self):
        print("\nEmpacotando JARs/APKs (alinhamento 4-byte + ZIP_STORED em resources.arsc)")
        for jar_name, folder_name in self.unpack_dirs.items():
            if jar_name not in self.target_jars:
                continue
            dir_path = self.current_dir / folder_name
            if not dir_path.exists():
                continue
            out_jar = self.current_dir / jar_name
            is_apk = jar_name.lower().endswith(".apk")
            all_entries = []
            for root, _, files in os.walk(dir_path):
                for file in sorted(files):
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, dir_path).replace("\\", "/")
                    all_entries.append((full_path, rel_path))

            stored_entries = []
            deflated_entries = []
            for full_path, rel_path in all_entries:
                if not is_apk or rel_path == "resources.arsc":
                    stored_entries.append((full_path, rel_path, zipfile.ZIP_STORED))
                else:
                    deflated_entries.append((full_path, rel_path, zipfile.ZIP_DEFLATED))

            with zipfile.ZipFile(out_jar, "w") as zipf:
                for full_path, rel_path, ctype in stored_entries + deflated_entries:
                    self._write_aligned_zip_entry(zipf, full_path, rel_path, ctype)

            final_out = self.output_dir / jar_name
            shutil.copy2(out_jar, final_out)
            print(f"  [OK] Salvo apenas o arquivo final: {final_out}")
            shutil.rmtree(dir_path, ignore_errors=True)

    def run_full_pipeline(self, existing_files) -> bool:
        if self.mode == "sysfix":
            label = "Correcao Internal Error Android System"
        elif self.mode == "fpsprops":
            label = "Spoof Games unlock Graficos e FPS"
        elif self.mode == "devicelevel":
            label = "Unlock DeviceLevel (v:1,c:3,g:3)"
        elif self.mode == "oneplus_clock":
            label = "Adicionar Clock OnePlus"
        elif self.mode == "fix_notif_delay":
            label = "Fix Delay Notificações"
        else:
            label = f"DSV (Android {self.android_version} / API {self.api_level})"

        print(f"\nIniciando pipeline {label}...")
        if not self.has_unpacked_dirs():
            for jar_file in existing_files:
                if not self.unpack_jar(jar_file):
                    print(f"[ERRO] Falha ao descompilar {jar_file}; abortando pipeline.")
                    return False
        else:
            print("[INFO] Pastas *_unpacked ja presentes; reaproveitando.")

        self.apply_selected_patch()
        if not self.repack_all_classes():
            print("[ERRO] Falha ao recompilar classes DEX com smali.jar; abortando empacotamento.")
            return False
        self.repack_all_jar_files()
        print(f"\n[OK] Concluido! Arquivos finais em: {self.output_dir}")
        return True

    def cleanup(self):
        try:
            self._tmp_handle.cleanup()
        except Exception:
            pass


def main():
    parser = argparse.ArgumentParser(description="DSV / HyperOS Smali Patcher CI")
    parser.add_argument(
        "--mode",
        required=True,
        choices=["dsv16", "sysfix", "fpsprops", "devicelevel", "oneplus_clock", "fix_notif_delay"],
    )
    parser.add_argument("--android-version", type=int, default=16)
    parser.add_argument("--input-dir", default="work/input")
    parser.add_argument("--output-dir", default="work/output")
    parser.add_argument("--fps-dir", default="assets/fps")
    parser.add_argument("--tools-dir", default="tools")
    parser.add_argument("--java-heap", default="")
    args = parser.parse_args()

    unpacker = FrameworkUnpacker(
        mode=args.mode,
        android_version=args.android_version,
        input_dir=Path(args.input_dir),
        output_dir=Path(args.output_dir),
        fps_dir=Path(args.fps_dir),
        tools_dir=Path(args.tools_dir),
        java_heap=args.java_heap,
    )
    try:
        if not unpacker.check_tools():
            sys.exit(1)
        existing_files = unpacker.check_target_files()
        if not existing_files or not unpacker.validate_strict_inputs():
            sys.exit(1)
        if not unpacker.run_full_pipeline(existing_files):
            sys.exit(1)
    finally:
        unpacker.cleanup()


if __name__ == "__main__":
    main()
