"""前端 API 桥接层（与桌面壳解耦）。"""

from __future__ import annotations

import os

from typing import TYPE_CHECKING

from memoria import __version__
from memoria.services.document import DocumentService
from memoria.services.import_engine import (
    ImportConflict,
    ImportResult,
    ImportScanResult,
    execute_import,
    parse_flat_file,
    pre_scan_import,
)
from memoria.storage.ui_settings import load_ui_settings, save_ui_settings, settings_path

if TYPE_CHECKING:
    from memoria.app.shell.host import WindowHost


class UIAPI:
    """暴露给前端 JS 的 API；异常转为 status dict。"""

    def __init__(
        self, kb_path: str | None = None, host: WindowHost | None = None
    ) -> None:
        self._svc = DocumentService(kb_path=kb_path)
        self._host = host
        if kb_path:
            from memoria.presentation.static_server import set_kb_root
            set_kb_root(kb_path)

    @property
    def kb_path(self) -> str | None:
        return self._svc.kb_path

    @kb_path.setter
    def kb_path(self, path: str | None) -> None:
        if path:
            self._svc.set_kb_path(path)
        else:
            self._svc.kb_path = None

    @property
    def frameless(self) -> bool:
        return bool(self._host and self._host.frameless)

    def dev_annotation_write(self, items: list[dict] | None) -> dict:
        """开发批注板：把当前批次完整写入 KB 的 .memoria/dev-annotations.jsonl。"""
        import json as _json
        import os as _os
        from pathlib import Path as _Path

        if _os.environ.get("MEMORIA_MODE") != "dev":
            return {"status": "ok", "written": 0, "reason": "not-dev"}
        kb = self.kb_path
        if not kb:
            return {"status": "ok", "written": 0, "reason": "no-kb"}
        path = _Path(kb) / ".memoria" / "dev-annotations.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        rows = items if isinstance(items, list) else []
        body = "".join(
            _json.dumps(row, ensure_ascii=False, default=str) + "\n"
            for row in rows
            if isinstance(row, dict)
        )
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text(body, encoding="utf-8")
        tmp.replace(path)
        return {"status": "ok", "written": len(rows), "path": str(path)}

    def dev_annotation_load(self) -> list[dict]:
        """开发批注板：读取后端批注；文件不存在或不可读时返回空列表。"""
        import json as _json
        import os as _os
        from pathlib import Path as _Path

        if _os.environ.get("MEMORIA_MODE") != "dev":
            return []
        kb = self.kb_path
        if not kb:
            return []
        path = _Path(kb) / ".memoria" / "dev-annotations.jsonl"
        if not path.is_file():
            return []
        out: list[dict] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                row = _json.loads(line)
            except Exception:
                continue
            if isinstance(row, dict):
                out.append(row)
        return out

    def select_directory(self) -> str:
        if self._host is None:
            return ""
        path = self._host.pick_directory()
        if path:
            self._svc.set_kb_path(path)
            from memoria.presentation.static_server import set_kb_root
            set_kb_root(path)
            return path
        return ""

    def set_kb_path(self, path: str) -> dict:
        try:
            self._svc.set_kb_path(path)
            from memoria.presentation.static_server import set_kb_root
            set_kb_root(path)
            return {"status": "ok", "path": path}
        except FileNotFoundError as e:
            return {"status": "error", "message": str(e)}

    def ensure_kb_root(self, path: str) -> dict:
        """仅同步服务端 _kb_root，不触发其他副作用（如重载 KB）"""
        from memoria.presentation.static_server import set_kb_root
        set_kb_root(path)
        return {"status": "ok"}

    def get_kb_path(self) -> str:
        return self._svc.kb_path or ""

    def get_remembered_kb_path(self) -> str:
        """前端启动时询问“是否自动打开上次知识库”。

        「新窗口」（MEMORIA_NO_KB=1）进程返回空串：前端据此停在欢迎页，
        不触发 resolveStartupKbPath 的 remembered 自动打开分支。
        """
        from memoria.app.runtime import no_auto_kb_env
        from memoria.storage.ui_settings import resolve_last_kb_path

        if no_auto_kb_env():
            return ""
        path = resolve_last_kb_path()
        return path or ""

    def get_recent_kbs(self) -> dict:
        """最近打开的知识库（按上次打开时间降序，固定数量）。"""
        from pathlib import Path

        from memoria.storage.ui_settings import resolve_recent_kb_paths

        paths = resolve_recent_kb_paths()
        # 显示名默认取目录名；重名时附加父目录名以便区分
        by_name: dict[str, int] = {}
        for p in paths:
            by_name[Path(p).name] = by_name.get(Path(p).name, 0) + 1
        items = []
        for p in paths:
            path = Path(p)
            name = path.name or p
            if by_name.get(name, 0) > 1:
                name = f"{path.parent.name} / {name}"
            items.append({"path": p, "name": name})
        return {"status": "ok", "items": items}

    def open_new_window(self, kb_path: str = "") -> dict:
        """文件 → 新窗口 / 打开最近：启动独立的新 Memoria 窗口进程。

        kb_path 为空 → 新窗口不打开任何知识库（欢迎页）。
        """
        from memoria.app.runtime import spawn_window

        return spawn_window(kb_path=kb_path or None)

    def close_kb(self) -> dict:
        self._svc.close_kb()
        from memoria.presentation.static_server import set_kb_root
        set_kb_root(None)
        return {"status": "ok"}

    def list_files(self) -> dict:
        try:
            data = self._svc.list_files()
            return {"status": "ok", "files": data["files"], "dirs": data["dirs"]}
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def file_rename(self, old_rel: str, new_name: str) -> dict:
        try:
            return self._svc.rename_file(old_rel, new_name)
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def file_delete(self, rel_path: str) -> dict:
        try:
            return self._svc.delete_file(rel_path)
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def file_create(self, rel_path: str, body: str = "") -> dict:
        try:
            return self._svc.create_file(rel_path, body=body)
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def dir_create(self, rel_path: str) -> dict:
        try:
            return self._svc.create_dir(rel_path)
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def dir_rename(self, old_rel: str, new_name: str) -> dict:
        try:
            return self._svc.rename_dir(old_rel, new_name)
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def dir_delete(self, rel_path: str) -> dict:
        try:
            return self._svc.delete_dir(rel_path)
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def load_document(self, rel_path: str) -> dict:
        try:
            return with_version(self._svc.load_document(rel_path), self._svc.kb_path, rel_path)
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def write_map_log(self, rel_path: str, body: str) -> dict:
        """写入映射调试日志到文件（追加模式）。"""
        import os
        if not self._svc.kb_path:
            return {"status": "error", "message": "未打开知识库"}
        full = os.path.join(self._svc.kb_path, rel_path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        try:
            with open(full, "a", encoding="utf-8") as f:
                f.write(body)
            return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def write_debug_log(self, filename: str, body: str) -> dict:
        """写入调试日志到 d:\\AAA_Jupyter\\Memoria\\logs\\ 目录（追加模式）。"""
        import os
        logs_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))), "logs")
        os.makedirs(logs_dir, exist_ok=True)
        full = os.path.join(logs_dir, filename)
        try:
            with open(full, "a", encoding="utf-8") as f:
                f.write(body)
            return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def save_document(self, rel_path: str, body: str, base_version: str = "", force: bool = False) -> dict:
        try:
            return guard_save(self._svc, rel_path, body, base_version, force)
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def resolve_kp_ranges(self, rel_path: str, body: str) -> dict:
        """按编辑器当前正文即时解析 KP 范围（不写盘）；M6b 结构编辑后即时校正 hover/列表。"""
        try:
            return self._svc.resolve_kp_ranges_for_editor(rel_path, body)
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def flush_durable(self) -> dict:
        """屏障持久化：manifest pending 批量落盘 + dirty 正文 fsync（G4 M6a）。"""
        try:
            return self._svc.durable_flush()
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def confirm_kp_range(
        self,
        rel_path: str,
        kp_id: str,
        name: str,
        start_line: int,
        end_line: int,
    ) -> dict:
        try:
            return self._svc.confirm_kp_range(
                rel_path, kp_id, name, start_line, end_line
            )
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def check_kp_id(self, kp_id: str, rel_path: str = "") -> dict:
        try:
            return self._svc.check_kp_id(kp_id, rel_path or None)
        except RuntimeError as e:
            return {"status": "error", "message": str(e), "available": False}

    def search(
        self,
        query: str,
        scope: str = "kb",
        limit: int = 20,
        modes: str | None = None,
        rel_path: str = "",
    ) -> dict:
        try:
            return self._svc.search_api(
                query,
                scope=scope,
                limit=limit,
                modes=modes,
                rel_path=rel_path or None,
            )
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def suggest_kp_merge(self, kp_id: str, rel_path: str = "") -> dict:
        try:
            return self._svc.suggest_kp_merge_api(kp_id, rel_path or None)
        except RuntimeError as e:
            return {"status": "error", "message": str(e), "available": False}

    def suggest_tags(self, rel_path: str, kp_id: str, limit: int = 8, temp_kp: dict | None = None) -> dict:
        try:
            return self._svc.suggest_tags_api(rel_path, kp_id, limit=limit, temp_kp=temp_kp)
        except RuntimeError as e:
            return {"status": "error", "message": str(e), "available": False}

    def suggest_description(self, rel_path: str, kp_id: str, temp_kp: dict | None = None) -> dict:
        try:
            return self._svc.suggest_description_api(rel_path, kp_id, temp_kp=temp_kp)
        except RuntimeError as e:
            return {"status": "error", "message": str(e), "available": False}

    def suggest_group_labels(self, groups: list) -> dict:
        try:
            return self._svc.suggest_group_labels_api(groups or [])
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def pick_snippet_line(
        self,
        rel_path: str,
        kp_id: str,
        which: str,
        line_number: int,
    ) -> dict:
        try:
            return self._svc.pick_snippet_line(rel_path, kp_id, which, line_number)
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def update_kp(
        self,
        rel_path: str,
        kp_id: str,
        name: str | None = None,
        tags: list[str] | None = None,
        description: str | None = None,
        tag_candidates: list | None = None,
        alias_candidates: list | None = None,
        aliases: list[str] | None = None,
        description_candidates: list | None = None,
    ) -> dict:
        try:
            kwargs: dict = {}
            if name is not None:
                kwargs["name"] = name
            if tags is not None:
                kwargs["tags"] = tags
            if description is not None:
                kwargs["description"] = description
            if tag_candidates is not None:
                kwargs["tag_candidates"] = tag_candidates
            if alias_candidates is not None:
                kwargs["alias_candidates"] = alias_candidates
            if aliases is not None:
                kwargs["aliases"] = aliases
            if description_candidates is not None:
                kwargs["description_candidates"] = description_candidates
            if not kwargs:
                return {"status": "error", "message": "无更新字段"}
            return self._svc.update_kp(rel_path, kp_id, **kwargs)
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def sync_implicit_proposals(self, rel_path: str, kp_id: str, temp_kp: dict | None = None) -> dict:
        try:
            return self._svc.sync_implicit_proposals_api(rel_path, kp_id, temp_kp=temp_kp)
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def delete_kp(self, rel_path: str, kp_id: str) -> dict:
        try:
            return self._svc.delete_kp(rel_path, kp_id)
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def rename_kp_id(self, old_id: str, new_id: str) -> dict:
        try:
            return self._svc.rename_kp_id(old_id, new_id)
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def resolve_link(self, target_id: str) -> dict:
        try:
            return self._svc.resolve_link(target_id)
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def resolve_links(self, target_ids: list[str]) -> dict:
        try:
            return self._svc.resolve_links(target_ids)
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def get_link_targets(self) -> dict:
        try:
            return self._svc.get_link_targets()
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def get_graph_data(self) -> dict:
        try:
            return self._svc.get_graph_data()
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def get_graph_audit(self) -> dict:
        try:
            return self._svc.get_graph_audit()
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def build_kb(self) -> dict:
        try:
            return self._svc.build_kb()
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def validate_kb(self) -> dict:
        try:
            return self._svc.validate_kb()
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    # ── G5.3 / M7b：重活入线程池，RPC 提交即返回（见 services/executor.py）────

    def validate_kb_async(self) -> dict:
        """把全库 validate 提交为后台作业：立即返回 job_id，RPC 不再被重活阻塞。

        task-69 P1：``coalesce_running=True`` —— 启动路径与静默检查可能同时提交同一
        知识库的全库校验，合并到同一个排队/执行中作业，避免重复跑 ~1s 只读审计。
        """
        from memoria.services.executor import get_executor

        if not self._svc.kb_path:
            return {"status": "error", "message": "未打开知识库"}
        kb = self._svc.kb_path
        return get_executor().submit(
            "validate_kb", lambda: self._svc.validate_kb(), key=kb, coalesce_running=True
        )

    def job_status(self, job_id: str) -> dict:
        """查询后台作业状态与结果（前端轮询用）。"""
        from memoria.services.executor import get_executor

        return get_executor().status(job_id)

    def jobs_snapshot(self) -> dict:
        """执行器观测：计数与在途作业数。"""
        from memoria.services.executor import get_executor

        snap = get_executor().snapshot()
        return {"status": "ok", **snap}

    def sync_manifest(self) -> dict:
        try:
            return self._svc.sync_manifest()
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def sync_pending(self) -> dict:
        try:
            return self._svc.sync_pending()
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def repair_path_cascade(self, apply: bool = False) -> dict:
        try:
            return self._svc.repair_path_cascade(apply=apply)
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def get_kb_pending(self) -> dict:
        try:
            return self._svc.get_kb_pending()
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def dismiss_pending(self, pending_id: str) -> dict:
        try:
            return self._svc.dismiss_pending(pending_id)
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def save_link_route(
        self,
        rel_path: str,
        anchor_text: str,
        target_ids: list[str],
        display_text: str = "",
        edge_type: str = "",
        source_id: str = "",
        old_anchor_text: str = "",
        old_display_text: str = "",
        occurrence: int = 0,
        update_markdown: bool = True,
        pool_ids: list[str] | None = None,
        target_edges: dict | None = None,
        relevance: float | None = None,
    ) -> dict:
        try:
            return self._svc.save_link_route(
                rel_path,
                anchor_text,
                target_ids,
                display_text=display_text or None,
                edge_type=edge_type or None,
                target_edges=target_edges,
                relevance=relevance,
                source_id=source_id or None,
                old_anchor_text=old_anchor_text or None,
                old_display_text=old_display_text or None,
                occurrence=occurrence,
                update_markdown=update_markdown,
                pool_ids=pool_ids,
            )
        except (RuntimeError, FileNotFoundError, ValueError) as e:
            return {"status": "error", "message": str(e)}

    def delete_link_route(
        self,
        rel_path: str,
        anchor_text: str,
        occurrence: int = 0,
    ) -> dict:
        try:
            return self._svc.delete_link_route(
                rel_path, anchor_text, occurrence=occurrence
            )
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def remove_link(
        self,
        rel_path: str,
        anchor_text: str,
        display_text: str = "",
        edge_hint: str = "",
        occurrence: int = 0,
    ) -> dict:
        try:
            return self._svc.remove_link(
                rel_path,
                anchor_text,
                display_text=display_text or None,
                edge_hint=edge_hint or None,
                occurrence=occurrence,
            )
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def scan_link_text_matches(
        self,
        rel_path: str,
        anchor_text: str,
        search_options: dict | None = None,
    ) -> dict:
        try:
            return self._svc.scan_link_text_matches_api(
                rel_path, anchor_text, search_options=search_options
            )
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def suggest_link_anchor_texts(
        self,
        rel_path: str,
        query: str,
        search_options: dict | None = None,
    ) -> dict:
        try:
            return self._svc.suggest_link_anchor_texts_api(
                rel_path, query, search_options=search_options
            )
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def detach_link_instance(
        self,
        rel_path: str,
        anchor_text: str,
        line_number: int,
    ) -> dict:
        try:
            return self._svc.detach_link_instance(rel_path, anchor_text, line_number)
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def format_text(
        self,
        rel_path: str,
        line_number: int,
        start_col: int,
        end_col: int,
        format_type: str,
        color: str | None = None,
    ) -> dict:
        try:
            return self._svc.format_text(
                rel_path, line_number, start_col, end_col, format_type, color
            )
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def apply_link_instances(
        self,
        rel_path: str,
        anchor_text: str,
        target_ids: list[str],
        selected_lines: list[int],
        display_text: str = "",
        edge_type: str = "",
        source_id: str = "",
        old_anchor_text: str = "",
        occurrence: int = 0,
        pool_ids: list[str] | None = None,
        search_options: dict | None = None,
        target_edges: dict | None = None,
        relevance: float | None = None, selected_spans: dict | None = None,
    ) -> dict:
        try:
            return self._svc.apply_link_instances(
                rel_path,
                anchor_text,
                target_ids,
                selected_lines,
                display_text=display_text or None,
                edge_type=edge_type or None,
                target_edges=target_edges,
                relevance=relevance,
                source_id=source_id or None,
                old_anchor_text=old_anchor_text or None,
                occurrence=occurrence,
                pool_ids=pool_ids,
                search_options=search_options, selected_spans=selected_spans,
            )
        except (RuntimeError, FileNotFoundError, ValueError) as e:
            return {"status": "error", "message": str(e)}

    def wrap_text_as_link(
        self,
        rel_path: str,
        selected_text: str,
        anchor_text: str,
        target_ids: list[str] | None = None,
        display_text: str = "",
        edge_type: str = "",
        source_id: str = "",
        target_edges: dict | None = None,
        relevance: float | None = None,
    ) -> dict:
        try:
            return self._svc.wrap_text_as_link(
                rel_path,
                selected_text,
                anchor_text,
                target_ids=target_ids,
                display_text=display_text or None,
                edge_type=edge_type or None,
                target_edges=target_edges,
                source_id=source_id or None,
                relevance=relevance,
            )
        except (RuntimeError, FileNotFoundError, ValueError) as e:
            return {"status": "error", "message": str(e)}

    def suggest_link_relevance(
        self,
        rel_path: str,
        anchor_text: str,
        target_id: str = "",
        target_ids: list[str] | None = None,
        edge_type: str = "",
        source_id: str = "",
    ) -> dict:
        try:
            return self._svc.suggest_link_relevance_api(
                rel_path,
                anchor_text,
                target_id=target_id,
                target_ids=target_ids,
                edge_type=edge_type or None,
                source_id=source_id or None,
            )
        except RuntimeError as e:
            return {"status": "error", "message": str(e)}

    def get_ui_settings(self) -> dict:
        try:
            path = settings_path()
            root = path.parent.parent
            rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else path.name
            return {
                "status": "ok",
                "settings": load_ui_settings(),
                "config_dir": str(path.parent),
                "settings_file": str(path),
                "settings_rel": rel,
            }
        except OSError as e:
            return {"status": "error", "message": str(e)}

    def get_window_chrome(self) -> dict:
        # 最小尺寸单一事实源：memoria/app/shell/host.py（壳与前端共用同一常量）
        from memoria.app.shell.host import WINDOW_MIN_HEIGHT, WINDOW_MIN_WIDTH

        host = self._host
        return {
            "status": "ok",
            "frameless": bool(host and host.frameless),
            "maximized": bool(host and host.maximized),
            "shell": host.kind if host else "none",
            "version": __version__,
            "min_width": WINDOW_MIN_WIDTH,
            "min_height": WINDOW_MIN_HEIGHT,
        }

    def window_resize_to(self, width: int, height: int, anchor: str) -> dict:
        if self._host is None:
            return {"status": "error", "message": "窗口不可用"}
        from memoria.app.shell.host import WINDOW_MIN_HEIGHT, WINDOW_MIN_WIDTH

        w = max(WINDOW_MIN_WIDTH, int(width))
        h = max(WINDOW_MIN_HEIGHT, int(height))
        try:
            self._host.resize(w, h, str(anchor or "se"))
            return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def window_move_to(self, x: int, y: int) -> dict:
        if self._host is None:
            return {"status": "error", "message": "窗口不可用"}
        try:
            self._host.move_to(int(x), int(y))
            return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def window_start_move(self) -> dict:
        if self._host is None:
            return {"status": "error", "message": "窗口不可用"}
        try:
            self._host.start_move()
            return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def window_begin_drag(self) -> dict:
        """前端检测到标题栏拖拽动作后调用：后端在 UI 线程发起原生
        标题栏拖动（ReleaseCapture + WM_NCLBUTTONDOWN HTCAPTION），
        鼠标捕获 / Aero Snap / 最大化下拉还原全部由 Windows 原生处理。"""
        if self._host is None:
            return {"status": "error", "message": "窗口不可用"}
        try:
            self._host.begin_drag()
            return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def window_restore_from_drag(
        self, screen_x: float, screen_y: float, ratio_x: float
    ) -> dict:
        if self._host is None:
            return {"status": "error", "message": "窗口不可用"}
        if not self._host.maximized:
            return {"status": "ok", "maximized": False}
        try:
            px, py, w, h = self._host.restore_from_drag(
                screen_x, screen_y, ratio_x
            )
            return {
                "status": "ok",
                "maximized": False,
                "x": px,
                "y": py,
                "width": w,
                "height": h,
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def window_minimize(self) -> dict:
        if self._host is None:
            return {"status": "error", "message": "窗口不可用"}
        try:
            self._host.minimize()
            return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def window_toggle_maximize(self) -> dict:
        if self._host is None:
            return {"status": "error", "message": "窗口不可用"}
        try:
            maximized = self._host.toggle_maximize()
            return {"status": "ok", "maximized": maximized}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def window_close(self) -> dict:
        if self._host is None:
            return {"status": "error", "message": "窗口不可用"}
        try:
            self._host.close()
            return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def save_ui_settings(self, partial: dict) -> dict:
        try:
            if not isinstance(partial, dict):
                return {"status": "error", "message": "settings 须为对象"}
            merged = save_ui_settings(partial)
            return {"status": "ok", "settings": merged}
        except OSError as e:
            return {"status": "error", "message": str(e)}

    # ── U12: 纯边 & no_build 管理 ──────────────────────────────────

    def create_edge(
        self,
        rel_path: str,
        source_id: str,
        target_id: str,
        edge_type: str,
        relevance: float | None = None,
    ) -> dict:
        try:
            return self._svc.create_edge(
                rel_path, source_id, target_id, edge_type,
                relevance=relevance,
            )
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def delete_edge(
        self,
        rel_path: str,
        source_id: str,
        target_id: str,
        edge_type: str,
    ) -> dict:
        try:
            return self._svc.delete_edge(
                rel_path, source_id, target_id, edge_type,
            )
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def set_contain_no_build(
        self,
        rel_path: str,
        parent_id: str,
        child_id: str,
        no_build: bool = True,
    ) -> dict:
        try:
            return self._svc.set_contain_no_build(
                rel_path, parent_id, child_id, no_build=no_build,
            )
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    # ── v0.2 作者流程：semantic contain 的 curation（仅人确认） ──────────

    def curate_contain(
        self,
        rel_path: str,
        source_id: str,
        target_id: str,
        assertion_source: dict,
        confirmed_by: str,
    ) -> dict:
        """人确认一条派生 contain 边为 semantic（整体-部分）；agent 只能提议、不得调用。"""
        try:
            return self._svc.curate_contain(
                rel_path, source_id, target_id, assertion_source,
                confirmed_by=confirmed_by,
            )
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    def remove_contain_curation(
        self,
        rel_path: str,
        source_id: str,
        target_id: str,
        confirmed_by: str,
    ) -> dict:
        """撤销 semantic curation（回到 structural）。"""
        try:
            return self._svc.remove_contain_curation(
                rel_path, source_id, target_id, confirmed_by=confirmed_by,
            )
        except (RuntimeError, FileNotFoundError) as e:
            return {"status": "error", "message": str(e)}

    # ── R11: 平面文件导入 ──────────────────────────────────────────

    def select_import_files(self) -> list[dict]:
        """Open file picker and return list of {name, content} for selected files."""
        if self._host is None:
            return []
        paths = self._host.pick_import_files()
        if not paths:
            return []
        result = []
        for p in paths:
            try:
                with open(p, "r", encoding="utf-8") as f:
                    content = f.read()
                result.append({"name": os.path.basename(p), "content": content})
            except Exception:
                continue
        return result

    # ── 图片资产管理（复制入库 .memoria/images/） ──

    def select_image_file(self) -> str:
        """打开图片选择对话框，返回本地路径（取消返回空串）。"""
        if self._host is None:
            return ""
        return self._host.pick_image_file() or ""

    def import_image(self, local_path: str) -> dict:
        """复制本地图片到 .memoria/images/（重名自动去重），返回相对路径。"""
        try:
            return self._svc.import_image(local_path)
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    def import_image_base64(self, name: str, data: str) -> dict:
        """剪贴板图片（base64 / data URL）入库，返回相对路径。

        2026-10-22 E25：WebView2 粘贴图片只能拿到 `File`/`Blob`（无本地路径），
        故新增本 RPC；**与 `import_image` 同一条落盘链**（`DocumentService` 内共用
        `_import_image_bytes`：MD5 去重 + registry 语义不变），错误口径也一致
        （`{"status": "error", "message": ...}`，前端据此显式报错）。
        """
        try:
            return self._svc.import_image_base64(name, data)
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    def list_images(self) -> dict:
        """列出 .memoria/images/ 全部图片资产（含注册状态：referenced / referencedBy）。"""
        try:
            return {"status": "ok", "images": self._svc.list_images()}
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    def unused_images(self) -> dict:
        """列出未被任何文档引用的图片资产（未注册图片）。"""
        try:
            return {"status": "ok", "images": self._svc.unused_images()}
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    def cleanup_unused_images(self, rel_paths: list[str] | None = None) -> dict:
        """清理未注册图片（图片管理器按钮显式触发）；rel_paths 为空时清理全部未引用图片。"""
        try:
            return self._svc.cleanup_unused_images(rel_paths)
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    def image_registry_auto_check(self) -> dict:
        """运行期轻量自动检查（打开知识库/定时触发）：基于磁盘注册表清理未引用图片。"""
        try:
            return self._svc.image_registry_auto_check()
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    def diagnose_image_refs(self) -> dict:
        """诊断"被文档引用但未成功注册"的图片引用（图片管理 → 检查异常引用）。"""
        try:
            return self._svc.diagnose_image_refs()
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    def fix_unregistered_image_refs(self) -> dict:
        """一键修复：把格式不可注册的 .memoria/images/ 图片引用改写为尖括号形式。"""
        try:
            return self._svc.fix_unregistered_image_refs()
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    # DEPRECATED(0.3.0): 统一入口请用 select_import_sources/import_scan/import_execute
    def pre_scan_import(self, file_contents: list[dict]) -> dict:
        """预扫描导入文件，检测 KP id 冲突。

        file_contents: [{"name": "batch1.txt", "content": "..."}]
        Returns ImportScanResult as dict.
        """
        try:
            if not self._svc.kb_path:
                return {"status": "error", "message": "未打开知识库"}
            sections: list = []
            for fc in file_contents or []:
                name = fc.get("name", "")
                content = fc.get("content", "")
                sections.extend(parse_flat_file(content, source_name=name))
            result = pre_scan_import(sections, self._svc.kb_path)
            return {
                "status": "ok",
                "total_files": result.total_files,
                "total_sections": result.total_sections,
                "total_kp_declarations": result.total_kp_declarations,
                "has_conflicts": result.has_conflicts,
                "conflict_report": result.conflict_report,
                "conflicts": [
                    {
                        "kp_id": c.kp_id,
                        "import_source": c.import_source,
                        "import_line": c.import_line,
                        "existing_file": c.existing_file,
                        "existing_name": c.existing_name,
                    }
                    for c in result.conflicts
                ],
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    # DEPRECATED(0.3.0): 统一入口请用 select_import_sources/import_scan/import_execute
    def execute_import(self, file_contents: list[dict], conflict_resolution: dict | None = None) -> dict:
        """执行导入。

        file_contents: [{"name": "batch1.txt", "content": "..."}]
        conflict_resolution: {"kp_id": "skip"|"overwrite"|"rename:new-id"}
        Returns ImportResult as dict.
        """
        try:
            if not self._svc.kb_path:
                return {"status": "error", "message": "未打开知识库"}
            sections: list = []
            for fc in file_contents or []:
                name = fc.get("name", "")
                content = fc.get("content", "")
                sections.extend(parse_flat_file(content, source_name=name))
            result = execute_import(
                sections, self._svc.kb_path, conflict_resolution=conflict_resolution or {}
            )
            return {
                "status": result.status,
                "files_written": result.files_written,
                "sidecars_written": result.sidecars_written,
                "kp_imported": result.kp_imported,
                "kp_skipped": result.kp_skipped,
                "kp_renamed": result.kp_renamed,
                "kp_overwritten": result.kp_overwritten,
                "errors": result.errors,
                "build_report": result.build_report,
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    # ── 0.3.0 统一导入（import-spec §10）：scan → preview → execute ──

    def select_import_sources(self, kind: str) -> dict:
        """按导入源类型弹选择框并返回 sources。

        flat_file → 多选文本并读取为 {name, content}；
        md_dir → 选择目录（后端递归收集 .md）；kb_bundle → 选择包目录。
        """
        from memoria.services.import_plan import FLAT_FILE, KB_BUNDLE, MD_DIR

        try:
            if kind == FLAT_FILE:
                if self._host is None:
                    return {"status": "ok", "kind": kind, "sources": []}
                paths = self._host.pick_import_files() or []
                sources: list[dict] = []
                for p in paths:
                    try:
                        with open(p, "r", encoding="utf-8") as f:
                            sources.append({"name": os.path.basename(p), "content": f.read()})
                    except OSError:
                        continue
                return {"status": "ok", "kind": kind, "sources": sources}
            if kind in (MD_DIR, KB_BUNDLE):
                if self._host is None or not hasattr(self._host, "pick_directory"):
                    return {"status": "error", "message": "当前壳不支持目录选择"}
                picked = self._host.pick_directory()
                if not picked:
                    return {"status": "ok", "kind": kind, "sources": []}
                return {"status": "ok", "kind": kind, "sources": [{"path": picked}]}
            return {"status": "error", "message": f"不支持的导入源 kind={kind!r}"}
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    def import_scan(self, kind: str, sources: list[dict]) -> dict:
        """0.3.0 统一扫描（只读）：返回 {status, preview(JSON), markdown}（import-spec §7/§8）。"""
        from memoria.services.import_plan import KINDS, build_import_preview

        try:
            if not self._svc.kb_path:
                return {"status": "error", "message": "请先打开知识库"}
            if kind not in KINDS:
                return {"status": "error", "message": f"不支持的导入源 kind={kind!r}"}
            if not sources:
                return {"status": "error", "message": "未选择导入源"}
            pv = build_import_preview(kind, sources, self._svc.kb_path)
            return {"status": "ok", "preview": pv.as_json(), "markdown": pv.as_markdown()}
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    def import_execute(self, kind: str, sources: list[dict], decisions: dict | None = None) -> dict:
        """0.3.0 统一执行：写 md/sidecar/图谱同步。

        decisions: {subject(rel_path 或 kp_id): "skip" | "overwrite" | "rename:<新名>"}
        """
        from memoria.services.import_executor import execute_import as execute_unified
        from memoria.services.import_plan import KINDS

        try:
            if not self._svc.kb_path:
                return {"status": "error", "message": "请先打开知识库"}
            if kind not in KINDS or not sources:
                return {"status": "error", "message": "kind/sources 无效"}
            decisions = decisions or {}
            bad = [
                k
                for k, v in decisions.items()
                if not (isinstance(v, str) and (v in ("skip", "overwrite") or v.startswith("rename:")))
            ]
            if bad:
                return {"status": "error", "message": f"非法 decisions: {', '.join(bad)}"}
            res = execute_unified(kind, sources, self._svc.kb_path, decisions)
            return {
                "status": res.status,
                "files_written": res.files_written,
                "files_unchanged": res.files_unchanged,
                "files_skipped": res.files_skipped,
                "files_renamed": res.files_renamed,
                "files_overwritten": res.files_overwritten,
                "sidecars_written": res.sidecars_written,
                "kp_imported": res.kp_imported,
                "kp_skipped": res.kp_skipped,
                "kp_renamed": res.kp_renamed,
                "kp_overwritten": res.kp_overwritten,
                "errors": res.errors,
                "build_report": res.build_report,
            }
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    def get_agent_prompt(self, lang: str = "zh-CN") -> dict:
        """读取程序内可复制的 Agent 整理提示词（单一事实源 resources/agent-prompts/）。"""
        from memoria.app.runtime import resources_dir

        try:
            res_root = resources_dir()
            candidates = [f"organize.{lang}.md", "organize.zh-CN.md"]
            for name in candidates:
                path = res_root / "agent-prompts" / name
                if path.is_file():
                    return {
                        "status": "ok",
                        "name": path.name,
                        "lang": lang,
                        "text": path.read_text(encoding="utf-8"),
                    }
            return {"status": "error", "message": "未找到整理提示词资源（agent-prompts/organize.*.md）"}
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    def get_kb_agent_prompt(self, lang: str = "zh-CN") -> dict:
        """读取程序内可复制的「知识库智能体指令」（resources/agent-prompts/kb-agent.*.md）。"""
        from memoria.app.runtime import resources_dir

        try:
            res_root = resources_dir()
            candidates = [f"kb-agent.{lang}.md", "kb-agent.zh-CN.md"]
            for name in candidates:
                path = res_root / "agent-prompts" / name
                if path.is_file():
                    return {
                        "status": "ok",
                        "name": path.name,
                        "lang": lang,
                        "text": path.read_text(encoding="utf-8"),
                    }
            return {"status": "error", "message": "未找到智能体指令资源（agent-prompts/kb-agent.*.md）"}
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    def install_kb_agent(self) -> dict:
        """把内置 Agent 工具包写入当前知识库 `.memoria/agent/`（幂等；不覆盖 review/）。

        设计见 docs/design/kb-agent.md §2/§7。
        """
        from memoria.services.kb_agent import install_kb_agent as _install

        try:
            return _install(self._svc.kb_path)
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    # 文档白名单：可在「Agent 整理提示词」弹窗内查看的格式说明（docs/reference，单一事实源）
    REFERENCE_DOCS = {
        "preview-formats.md": "preview-formats.md",
    }

    def get_reference_doc(self, name: str = "preview-formats.md") -> dict:
        """读取应用内格式说明文档（供弹窗内查看/复制）。

        单一事实源 docs/reference/{name}：开发态直接读仓库文件；发布态读随包
        资源 resources/docs/{name}（白名单登记于 packaging/build.py
        _REFERENCE_DOC_BUNDLE，构建时随包拷贝）。仅放行白名单文件。
        """
        from memoria.app.runtime import is_frozen, repo_root, resources_dir

        try:
            real = self.REFERENCE_DOCS.get(str(name or ""))
            if not real:
                return {"status": "error", "message": f"不支持的文档: {name!r}"}
            if is_frozen():
                path = resources_dir() / "docs" / real
                note = f"resources/docs/{real}"
            else:
                path = repo_root() / "docs" / "reference" / real
                note = f"docs/reference/{real}"
            if not path.is_file():
                return {
                    "status": "error",
                    "message": f"文档不存在: {real}（{note}；发布包需在 build.py 登记随包）",
                }
            return {
                "status": "ok",
                "name": real,
                "text": path.read_text(encoding="utf-8"),
                "note": note,
            }
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    # ── M1 应用内对话（services/agent/**，见 design/dsh-agent-port.md）──────
    # 只读问答 + 端点配置读写：配置落在程序目录 `config/agent.json`
    # （`llm/config.py` 的 `config_file_path()`），会话事实源是
    # `<kb>/.memoria/agent/sessions/*.jsonl`（services/agent/session/store.py）。

    def _agent_config_view(self) -> dict:
        """端点配置的对外视图：**只出掩码，绝不出明文密钥**。"""
        from memoria.services.agent.llm import load_config, mask_secret, read_raw_config
        from memoria.services.agent.llm.config import config_file_path, is_enabled, status_refresh_ms, transcript_mode

        config = load_config()
        path = config_file_path()
        root = path.parent.parent
        rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else path.name
        return {
            "enabled": is_enabled(),
            "base_url": config.base_url,
            "model": config.model,
            "timeout_s": config.timeout_s, "status_refresh_ms": status_refresh_ms(), "transcript_mode": transcript_mode(),
            "has_key": config.has_api_key,
            "key_masked": mask_secret(config.api_key),
            "source": config.source,
            "config_file": str(path),
            "config_rel": rel,
            "config_keys": sorted(read_raw_config()),
        }

    def agent_get_config(self) -> dict:
        """读取对话面板的端点配置（密钥只回掩码）。"""
        try:
            return {"status": "ok", **self._agent_config_view()}
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "code": "config_error", "message": str(e)}

    def agent_save_config(self, patch: dict | None = None) -> dict:
        """浅合并写入端点配置；`api_key` 仅在传入非空新值时覆盖。"""
        from memoria.services.agent.llm import save_config

        try:
            save_config(patch if isinstance(patch, dict) else {})
            return {"status": "ok", **self._agent_config_view()}
        except Exception as e:  # noqa: BLE001 —— 配置非法（如超时非正数）以结构化错误返回
            return {"status": "error", "code": "config_error", "message": str(e)}

    def agent_ask_start(self, question: str, kb_path: str | None = None, session_id: str | None = None, attachments: list[dict] | None = None) -> dict:
        """提交一次只读问答作业：立即返回 `{status, job_id}`（不阻塞 RPC 线程）。

        前置校验（未开库 / 问题为空 / 出网已关 / 未配置端点 / 已有 ask 在飞）
        一律返回结构化错误 `{status:"error", code, message}`，不抛裸异常。
        `kb_path` 省略时用当前已打开的知识库。
        `session_id` 省略/为空 ⇒ 全新会话；非空 ⇒ **续聊**（后端按该会话文件
        回放历史，见 `services/agent/session/history.py::build_history`）。
        该参数为**追加的可选参数**：既有两参调用语义与返回结构完全不变。
        单飞 `busy` 可被 `agent_ask_cancel` **立即解除**（M1 收尾的真取消）。
        """
        from memoria.services.agent.ask_stream import get_ask_jobs

        kb = kb_path or self._svc.kb_path
        if not kb:
            from memoria.services.agent.ask_stream import CODE_NO_KB

            return {"status": "error", "code": CODE_NO_KB, "message": "请先打开知识库"}
        if attachments:
            # 2026-09-23 图像输入：附件两道关 —— ① 形状/准入（是否落在附件目录、数量上限）；
            # ② 模型门禁（官方口径：deepseek-flash 支持图像理解、deepseek-v4-pro 不支持，
            #    未收录一律按"不收图"）。都在**提交作业之前**挡，用户立刻拿到可操作提示。
            from memoria.services.agent import attachments as attachments_mod
            from memoria.services.agent.llm.config import load_config
            from memoria.services.agent.llm.vision import CODE_NO_IMAGE_SUPPORT, gate_message, supports_image_input

            try:
                atts = attachments_mod.normalize(attachments)
            except attachments_mod.AttachmentError as exc:
                return {"status": "error", "code": exc.code, "message": exc.message}
            try:
                model = (load_config().model or "").strip()
            except Exception:  # noqa: BLE001 —— 读配置失败时按"未知模型 = 不收图"处理（fail-closed）
                model = ""
            if atts and not supports_image_input(model):
                return {"status": "error", "code": CODE_NO_IMAGE_SUPPORT, "message": gate_message(model)}
        else:
            atts = None
        return get_ask_jobs().start(kb, question, session_id=session_id, service=self._svc, attachments=atts)

    def agent_attach_image(self, name: str, data: str) -> dict:
        """把一张图片落到 `<kb>/.memoria/agent/attachments/`，返回可随提问发出的引用（2026-09-23）。

        `data` = **纯 base64**（不带 `data:` 前缀）；`name` = 原始文件名（服务端会清洗）。
        返回 `{status:"ok", rel_path, media_type, name, bytes, deduped}`；
        失败一律结构化 `{status:"error", code, message}`（`IMAGE_TOO_LARGE` / `UNSUPPORTED_IMAGE_TYPE` /
        `INVALID_IMAGE_BASE64` / `NO_KB` / `BAD_FIELD`）。

        为什么要这条 RPC：WebView 里 `dataTransfer.files` 拿不到真实磁盘路径 ⇒ 只能把字节传进来落库。
        **按内容去重**（同名摘要直接复用），故重复拖同一张图不会占双份盘。
        """
        from memoria.services.agent import attachments as attachments_mod
        from memoria.services.agent.ask_stream import CODE_NO_KB

        kb = self._svc.kb_path
        if not kb:
            return {"status": "error", "code": CODE_NO_KB, "message": "请先打开知识库"}
        if not isinstance(name, str) or not isinstance(data, str):
            return {"status": "error", "code": "BAD_FIELD", "message": "参数必须是字符串"}
        try:
            raw = attachments_mod.decode_base64(data)
            return {"status": "ok", **attachments_mod.save_image(kb, name, raw)}
        except attachments_mod.AttachmentError as exc:
            return {"status": "error", "code": exc.code, "message": exc.message}
        except OSError as exc:  # 落盘失败（权限/盘满）也要给可展示错误
            return {"status": "error", "code": "BAD_FIELD", "message": f"写入附件目录失败：{exc}"}

    def agent_ask_poll(self, job_id: str, cursor: int = 0, reasoning_cursor: int = 0, process_cursor: int = 0) -> dict:
        """轮询问答作业：返回 `cursor` 之后的增量文本与最终产物（伪流式）。

        返回 `{status:"running"|"done"|"error", delta, cursor, reasoning_delta, process_delta,
        reasoning_cursor, process_cursor, answer, anchors, tool_calls, usage, session_id, stop_reason,
        cancelled, error, ...}`；`status:"error"` 含稳定 `code`。被「停止」后为 `status:"done"` +
        `stop_reason:"aborted"`（`answer` 为已生成的部分文本、`cancelled:true`）；`reasoning_delta` / `process_delta` / 对应游标为 AG08 与 2026-09-22 追加（只增不改；思考、正文、过程行各自独立游标；思考与过程行**随会话落盘、可回放** —— 见 `ask_stream.py`）。
        """
        from memoria.services.agent.ask_stream import get_ask_jobs

        return get_ask_jobs().poll(job_id, cursor, reasoning_cursor, process_cursor)

    def agent_ask_cancel(self, job_id: str) -> dict:
        """**真取消**一个在飞问答作业（M1 收尾新增，幂等）。

        置取消令牌 ⇒ 后端停止消费模型流（关闭底层 HTTP 响应、不再烧 token），
        并**立即**释放单飞 `busy`（随后可马上 `agent_ask_start` 新提问）。
        返回 `{status:"ok", job_id, cancelled, job_status}`；未知作业 ⇒
        `{status:"error", code:"unknown_job", message, job_id, cancelled:false}`；
        已结束的作业 ⇒ `{status:"ok", cancelled:false}`（无可取消者）。不抛裸异常。
        """
        from memoria.services.agent.ask_stream import get_ask_jobs

        try:
            return get_ask_jobs().cancel(job_id)
        except Exception as e:  # noqa: BLE001 —— 取消面同样只回结构化错误
            return {
                "status": "error",
                "code": "cancel_failed",
                "message": str(e),
                "job_id": str(job_id or ""),
                "cancelled": False,
            }

    # ── M1c 会话历史：列表 / 载入（只读） + 删除（M1 收尾）────────────────

    #: `agent_sessions_list` 单次返回的最大会话数（按修改时间倒序取最新）。
    SESSION_LIST_LIMIT = 30

    def _agent_kb(self, kb_path: str | None) -> str | None:
        """解析要操作的知识库根（显式入参优先，否则当前已打开的库）。"""
        kb = kb_path or self._svc.kb_path
        return kb if kb and os.path.isdir(kb) else None

    def agent_sessions_list(self, kb_path: str | None = None) -> dict:
        """列出库内会话（**只读**，不写盘）：按文件修改时间倒序，最多 30 条。

        每条含 `session_id` / `modified_at`（epoch 毫秒）/ `turn_count` /
        `preview`（首条提问前 80 字）/ `title`（同首条提问前 40 字）/ `capped`。

        **去读放大（M1 收尾）**：摘要改走 `summarize_session_file()` 的**原始行扫描**
        （不做整体 JSON 解析），单份会话最多只读 `SESSION_SCAN_MAX_BYTES`（2 MiB）；
        因此 `turn_count` 是「**扫描上限内**的 `user/message` 事件行数」，
        `capped:true` 表示该份会话超过上限、统计被截断（其余字段语义不变）。
        单份会话损坏只跳过该条。
        """
        from memoria.services.agent.session import list_sessions, summarize_session_file

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        try:
            rows = list_sessions(kb)[: self.SESSION_LIST_LIMIT]
        except OSError as e:
            return {"status": "error", "code": "session_failed", "message": str(e)}
        sessions: list[dict] = []
        for row in rows:
            session_id = str(row.get("session_id") or "")
            try:
                # 复用 list_sessions 已 stat 到的字节数（免重复 stat）；只读上限内字节
                summary = summarize_session_file(
                    str(row.get("path") or ""), size=int(row.get("size_bytes") or 0) or None
                )
            except (OSError, ValueError):
                continue  # 单份会话损坏不拖垮整个列表
            sessions.append(
                {
                    "session_id": session_id,
                    "modified_at": row.get("modified_at"),
                    "turn_count": summary["turn_count"],
                    "preview": summary["preview"],
                    "title": summary["title"],
                    "capped": summary["capped"],
                }
            )
        return {"status": "ok", "sessions": sessions, "count": len(sessions)}

    def agent_session_load(self, session_id: str, kb_path: str | None = None) -> dict:
        """载入一个会话的渲染视图（**只读**，不写盘）。

        返回 `{status:"ok", session_id, messages:[{role:"user"|"assistant"|"system", text, anchors?, process?, usage?, reasoning?, images?, kind?, covered?, summary_chars?}], context_usage?}`（`process` = 该轮过程行：更早助手正文/思考/工具行，无过程内容时不出现该键；`usage` = 该轮的 token 用量，取自 `loop/end.usage`，**没落过就不出现该键** —— 面板据此在重载/重启后仍能显示末条回话的用量行，见 `history.py` 末尾「逐轮 token 用量回放」；**2026-10-25（task-91）只增**：`role:"system"` = 压缩事件回放行，`context_usage` = 字符预算占用 `{chars, max_chars, threshold_chars, compacted_times}`（只读派生，口径与压缩判定同源，见 `history.session_context_usage()`；缺席/`null` ⇒ 未知，前端必须容忍）。
        锚点归属：按轮汇总该轮 `tool/result.anchors`，去重后挂在该轮 assistant 气泡上
        （口径见 `services/agent/session/history.py::conversation_messages`）。
        未知/非法会话 ⇒ `{status:"error", code:"unknown_session", message}`。
        """
        from memoria.services.agent.session import conversation_messages, session_file

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        sid = (session_id or "").strip()
        if not sid:
            return {"status": "error", "code": "unknown_session", "message": "会话 id 为空"}
        try:
            path = session_file(kb, sid)
        except ValueError as e:
            return {"status": "error", "code": "unknown_session", "message": str(e)}
        if not os.path.isfile(path):
            return {"status": "error", "code": "unknown_session", "message": f"会话不存在：{sid}"}
        try:
            messages = conversation_messages(kb, sid, include_compaction=True)
        except (OSError, ValueError) as e:
            return {"status": "error", "code": "session_failed", "message": str(e)}
        return {"status": "ok", "session_id": sid, "messages": messages, "context_usage": _agent_context_usage(kb, sid)}

    def agent_session_delete(self, session_id: str, kb_path: str | None = None) -> dict:
        """删除一个会话文件（M1 收尾新增）：**本产品首次允许写知识库**。

        写入范围被压到最小：**只删** `<kb>/.memoria/agent/sessions/<id>.jsonl`
        这一个由产品自己管理的运行时产物（会话目录是对话事实源，不是知识内容；
        正文、sidecar、manifest、图片等一律不碰）。删除目标由
        `session/store.py::session_file()` 解析——其 id 正则（`^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$`）
        与目录拼接天然挡住目录穿越；此处再加一道**目录归属校验**（解析后的父目录
        必须等于会话目录），双保险。

        返回 `{status:"ok", deleted:true, session_id}`；id 非法或会话不存在 ⇒
        `{status:"error", code:"unknown_session", message}`；删除失败（占用/权限）⇒
        `{status:"error", code:"session_failed", message}`。不抛裸异常。
        """
        from memoria.services.agent.session import session_file, sessions_dir

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        sid = (session_id or "").strip()
        if not sid:
            return {"status": "error", "code": "unknown_session", "message": "会话 id 为空"}
        try:
            path = session_file(kb, sid)
        except ValueError as e:
            return {"status": "error", "code": "unknown_session", "message": str(e)}
        # 目录归属校验：只允许删会话目录内的文件（防穿越的第二道闸）
        if os.path.realpath(os.path.dirname(path)) != os.path.realpath(sessions_dir(kb)):
            return {"status": "error", "code": "unknown_session", "message": f"非法会话路径：{sid}"}
        if not os.path.isfile(path):
            return {"status": "error", "code": "unknown_session", "message": f"会话不存在：{sid}"}
        try:
            os.remove(path)
        except OSError as e:
            return {"status": "error", "code": "session_failed", "message": str(e)}
        return {"status": "ok", "deleted": True, "session_id": sid}

    def agent_session_rename(self, session_id: str, title: str, kb_path: str | None = None) -> dict:
        """给会话**改名**（历史列表右键菜单用）：本质是**追加**一条 `session/title` 事件（最新者胜）。

        为什么"追加"而不是"就地改写文件"：`services/agent/title.py` 的设计口径就是
        "任何 `session/title` 都算、**最新者胜**"（该模块政策一节明说"将来接改名 UI 无需改回放"），
        `history.summarize_session_file()` 的原始行扫描也取**最后一个**命中行 ⇒ 追加即可：
        **事件流只追加、历史不被改写**，回放与列表两侧零改动。

        写入范围与 `agent_session_delete` 同级：只写 `<kb>/.memoria/agent/sessions/<id>.jsonl`，
        不碰正文 / sidecar / manifest / 图片；id 与"目录归属"两道校验同前。标题经
        `title.clean_title_text()` 规范化，并按 `title.TITLE_MAX_BYTES` 上限**拒绝**（不截断 —— 截断会
        悄悄改掉用户输入；`fold_title()` 把空标题视作没有，故空标题一律拒写）。

        返回 `{status:"ok", session_id, title}`；id 非法 / 会话不存在 ⇒ `code:"unknown_session"`；
        标题为空 / 过长 / 写入失败 ⇒ `code:"session_failed"`。不抛裸异常。
        """
        from memoria.services.agent.session import SessionStore, session_file, sessions_dir
        from memoria.services.agent.title import SESSION_TITLE, TITLE_MAX_BYTES, clean_title_text

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        sid = (session_id or "").strip()
        if not sid:
            return {"status": "error", "code": "unknown_session", "message": "会话 id 为空"}
        cleaned = clean_title_text((title or "").strip())
        if not cleaned:
            return {"status": "error", "code": "session_failed", "message": "标题为空"}
        if len(cleaned.encode("utf-8")) > TITLE_MAX_BYTES:
            return {
                "status": "error",
                "code": "session_failed",
                "message": f"标题过长（上限 {TITLE_MAX_BYTES} 字节）",
            }
        try:
            path = session_file(kb, sid)
        except ValueError as e:
            return {"status": "error", "code": "unknown_session", "message": str(e)}
        # 目录归属校验：只允许写会话目录内的文件（防穿越的第二道闸，与删除同口径）
        if os.path.realpath(os.path.dirname(path)) != os.path.realpath(sessions_dir(kb)):
            return {"status": "error", "code": "unknown_session", "message": f"非法会话路径：{sid}"}
        if not os.path.isfile(path):
            return {"status": "error", "code": "unknown_session", "message": f"会话不存在：{sid}"}
        try:
            store = SessionStore(kb, sid)
            store.append(
                SESSION_TITLE,
                {"title": cleaned, "message_seqs": [], "source": {"kind": "user"}},
            )
            store.flush()  # 改名的即时性靠它：append 已尽力 flush，这里再上一道 fsync 屏障
        except (OSError, ValueError) as e:
            return {"status": "error", "code": "session_failed", "message": str(e)}
        return {"status": "ok", "session_id": sid, "title": cleaned}

    # ── Agent 用量报告（只读；为后续 token benchmark 前置）───────────────

    def agent_usage_stats(self, kb_path: str | None = None, session_id: str | None = None) -> dict:
        """聚合会话 `loop/end.usage` 的 token 用量（**只读**，不写盘）。

        `session_id` 省略 ⇒ 统计库内全部会话；非空 ⇒ 只统计该会话。
        返回 `{status:"ok", kb_path, sessions:[按会话汇总...], turns:[逐轮行...],
        summary:{sessions, turns, prompt, completion, total, cache_hit, cache_miss,
        hit_rate, estimated_turns, cache_unknown_turns}}`（口径与已知限制见
        `services/agent/usage_report.py` 模块 docstring）。**命中率在 cache 数据
        未知时为 `None`（"未知"），不写 0**；老会话缺 cache 字段的轮次计入
        `cache_unknown_turns`。
        未知/非法会话 ⇒ `{status:"error", code:"unknown_session", message}`；
        读取失败 ⇒ `code:"usage_failed"`。不抛裸异常。
        """
        from memoria.services.agent.session import session_file
        from memoria.services.agent.usage_report import usage_stats

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        sid = (session_id or "").strip()
        if sid:
            try:
                path = session_file(kb, sid)
            except ValueError as e:
                return {"status": "error", "code": "unknown_session", "message": str(e)}
            if not os.path.isfile(path):
                return {"status": "error", "code": "unknown_session", "message": f"会话不存在：{sid}"}
        try:
            report = usage_stats(kb, sid or None)
        except (OSError, ValueError) as e:
            return {"status": "error", "code": "usage_failed", "message": str(e)}
        return {"status": "ok", **report}

    def agent_balance(self) -> dict:
        """查询端点账户**余额**（只读、可选、fail-open；**出网关闭时一律不发请求**）。

        返回 `{status, text, currency?, total?, code?, message?}`，其中
        `status ∈ ok | disabled | no_key | unsupported | error`，`text` **永远可直接贴到界面**
        （未知/不可用时是 `—`）。支持的端点与判定方式见
        `services/agent/llm/balance.py` 的模块 docstring（DeepSeek `/user/balance`、
        Moonshot `/v1/users/me/balance`；OpenAI 官方无余额端点 ⇒ `unsupported`）。
        任何异常都在此收敛为 `status="error"`，不抛给界面。
        """
        from memoria.services.agent.llm.balance import fetch_balance

        try:
            return fetch_balance()
        except Exception as e:  # noqa: BLE001 —— 余额是"顺手看一眼"的能力，绝不打断界面
            return {"status": "error", "code": "balance_failed", "text": "—", "message": str(e)}

    def agent_usage_cost(self, session_id: str | None = None) -> dict:
        """按**官方价目表**估算 token 成本（只读、纯本地、不联网、fail-open）。

        与 `agent_usage_stats` 的分工：那条给 token 用量与命中率（**事实**），这条只给
        **金额**（派生量）。口径见 `services/agent/llm/pricing.py`：**逐轮**按其事件时间定
        高峰/空闲价后求和（峰谷价差一倍，所以不能先加 token 再乘一个价）；模型取**已保存
        的配置**（与状态 bar 显示的模型同源）。`session_id` 省略 ⇒ 统计库内全部会话
        （要扫全库，调用方应只在需要时用）。

        返回 `{status:"ok", kb_path, session_id, cost:{...}}`；`cost.priced=False` 表示
        一个可计价轮次都没有（模型未收录 / 旧记录缺 cache 明细 / 缺事件时间）⇒ 界面应显示
        `—` 而**不是** `¥0`。出错一律收敛成 `{status:"error", code, message}`，不抛给界面。
        """
        from memoria.services.agent.llm.config import load_config
        from memoria.services.agent.llm.pricing import estimate
        from memoria.services.agent.usage_report import usage_stats

        kb = self._agent_kb(None)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        sid = (session_id or "").strip()
        try:
            report = usage_stats(kb, sid or None)
            cost = estimate(report.get("turns") or [], load_config().model)
        except (OSError, ValueError) as e:
            return {"status": "error", "code": "usage_failed", "message": str(e)}
        except Exception as e:  # noqa: BLE001 —— 成本是附加信息，取不到不该影响界面主流程
            return {"status": "error", "code": "cost_failed", "message": str(e)}
        return {"status": "ok", "kb_path": kb, "session_id": sid or None, "cost": cost}

    # ── M3a ④：计划 API 的 RPC 暴露（四个只读面 + apply + undo）───────────────────
    # 前端唯一消费者是 `js/plan-confirm.js`：preview（dry-run）→ 人**逐条勾选** → apply → 可撤销。
    # §9 的两条硬规矩由「preview 下发 `base_versions` + apply 原样传回」与「apply 期间前端忙位」共同
    # 兑现：盘上版本一变就**整批拒**（`stale_write`，且此刻**尚未建备份**）；勾选是**编译前**的选择
    # （未勾的 op 由前端从 plan.ops 里去掉），因此不引入"部分执行"。只读面**零落盘**，且一律复用
    # `plan.py` 的同一套校验器（不另写宽松判断 —— 否则会出现"人 UI 拒绝、agent 放行"的漂移）。

    def _plan_service(self, kb: str):
        """当前库 ⇒ 复用应用侧 `DocumentService`（同一份缓存与 KP 唯一性判定）；别的库 ⇒ `None`（plan 层自建）。"""
        return self._svc if kb == self._svc.kb_path else None

    def agent_plan_validate(self, plan: dict | None = None, kb_path: str | None = None) -> dict:
        """**只读面①**：结构 + 语义校验（**不碰盘**）；错误按 `op_id` 返回，有错即**拒整批**（§2.3.3）。"""
        from memoria.services.agent.plan import validate_plan

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        try:
            return validate_plan(kb, plan if isinstance(plan, dict) else None, service=self._plan_service(kb))
        except (OSError, ValueError) as e:
            return {"status": "error", "code": "validate_failed", "message": str(e)}

    def agent_plan_preview(self, plan: dict | None = None, kb_path: str | None = None) -> dict:
        """**只读面②**：dry-run —— 将改哪些文件、哪些行 + 逐行 before/after + `base_versions`。

        `base_versions` 是"人看过的那一版"；确认后**原样**交给 `agent_plan_apply`（§9 规则 ①）。
        """
        from memoria.services.agent.plan import preview_plan

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        try:
            return preview_plan(kb, plan if isinstance(plan, dict) else None, service=self._plan_service(kb))
        except (OSError, ValueError) as e:
            return {"status": "error", "code": "preview_failed", "message": str(e)}

    def agent_plan_resolve(self, target: str = "", kb_path: str | None = None) -> dict:
        """**只读面③**：目标解析（KP id / 文件 stem → `ok` / `ambiguous` / `not_found` + 候选）。"""
        from memoria.services.agent.plan import resolve_target

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        try:
            return resolve_target(kb, target or "")
        except (OSError, ValueError) as e:
            return {"status": "error", "code": "resolve_failed", "message": str(e)}

    def agent_plan_audit(self, kb_path: str | None = None) -> dict:
        """**只读面④**：全库一致性审计（复用 `DocumentService.validate_kb()`，不另写一份）。

        只支持**当前已打开**的库（审计要复用应用侧那份已装载的服务；换库请先 `open_kb`）。
        `errors` / `warnings` 是**条数**，明细在 `files` / `kb_integrity` / `graph_audit` 里。
        """
        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        if kb != self._svc.kb_path:
            return {"status": "error", "code": "kb_mismatch", "message": "全库审计只支持当前已打开的知识库"}
        try:
            return {**self._svc.validate_kb(), "kb_path": kb}
        except (OSError, RuntimeError) as e:
            return {"status": "error", "code": "audit_failed", "message": str(e)}

    def agent_plan_apply(
        self,
        plan: dict | None = None,
        kb_path: str | None = None,
        session_id: str | None = None,
        base_versions: dict | None = None,
    ) -> dict:
        """执行整批（**all-or-nothing**）：写前备份 → 原语 → 写后哈希 → 审计 → 一致性恢复。

        `session_id` 省略 ⇒ 归入 `ui-plan` 伪会话（备份目录与审计都用它，**返回值里带回**
        `session_id`/`txid` ⇒ 撤销时原样传回即可）。`base_versions` 用 `agent_plan_preview` 给的那份。
        失败语义：校验/编译不过 ⇒ 未建备份未写盘；备份失败 ⇒ **零写入**；任一原语失败 ⇒ 整批回滚。
        """
        from memoria.services.agent.apply import apply_plan, recover_after_write

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        sid = (session_id or "").strip() or "ui-plan"
        service = self._plan_service(kb)
        try:
            result = apply_plan(
                kb,
                plan if isinstance(plan, dict) else None,
                session_id=sid,
                base_versions=base_versions if isinstance(base_versions, dict) else None,
                service=service,
                origin="human",
            )
        except (OSError, ValueError) as e:
            return {"status": "error", "code": "apply_failed", "message": str(e), "session_id": sid}
        result["session_id"] = sid
        if result.get("status") == "ok":
            # 一致性恢复（§2.3.2 第 5 条）：清受影响文件的解析缓存 + 全库校验（缓存不清则界面显示旧正文）
            result["recover"] = recover_after_write(kb, result.get("files") or [], service=service)
        return result

    def agent_plan_undo(self, kb_path: str | None = None, session_id: str | None = None, txid: str | None = None) -> dict:
        """撤销：**一键回到这次对话开始前**（人 2026-09-21 定稿：「一键生效，不再有被阻止」）。

        目标状态 = 会话**起点快照**（`<session>/origin/`，第一次写入前拍下、**不参与 FIFO 淘汰**）
        —— 与 git 的 `revert` 同构：指向一个状态，而不是回放路径。覆盖前**自动兜底**（把将被覆盖的
        当前版本另存为 `manual-force` 批次）⇒ 覆盖 ≠ 丢数据，因此**不再有 `external_change` 这类
        "被拒绝"**（人点撤销即明示决定，§9 规则 ③）。

        给了 `txid` 则只撤那一批（细粒度入口，留给调试与将来的手动档）。成功后跑一致性恢复
        （清解析缓存 + `validate_kb()`）。
        """
        from memoria.services.agent.apply import recover_after_write
        from memoria.services.agent.backup import restore_batch, restore_session

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        sid = (session_id or "").strip()
        if not sid:
            return {"status": "error", "code": "no_session", "message": "撤销需要 session_id（apply 的返回值里有）"}
        service = self._plan_service(kb)
        try:
            result = restore_batch(kb, sid, txid) if txid else restore_session(kb, sid)
        except (OSError, ValueError) as e:
            return {"status": "error", "code": "undo_failed", "message": str(e)}
        if result.get("status") == "ok":
            rels = [str(row.get("rel_path") or "") for row in (result.get("files") or []) if isinstance(row, dict)]
            result["recover"] = recover_after_write(kb, rels, service=service)
        return result

    def agent_plan_pending(self, kb_path: str | None = None) -> dict:
        """取走 agent 侧**已写入、尚未展示**的写回执（回执卡的入口）。

        2026-09-21 起 agent **直接落盘**（`propose_write` 在工具调用内写入，见设计 §4 Q7），
        这里排的是"刚写完什么"的回执 `{plan, preview, result, session_id}`；前端在每轮问答收尾
        （`agent_ask_poll` 报 `done`/`error`）取一次，**取走即清空**。
        返回 `{status:"ok", records:[…], plans:[…]}`（`plans` 是同批记录的 plan 列表，
        为旧调用方保留；没有记录就是两个空表）。
        """
        from memoria.services.agent.tools.kb import take_proposals

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        records = take_proposals(kb)
        return {"status": "ok", "records": records, "plans": [row.get("plan") for row in records]}

    # ── WP3：S10 proposal 人确认 + preflight（只到 PREFLIGHT_OK；无 apply）──────
    # 这些 RPC 只由 UI/presenter 调用；agent 工具面没有这些入口。actor_role 仅用于
    # 防御性拒绝 agent 直调，不是认证机制（真正的边界是工具面不可达 + 人类操作）。
    def agent_proposal_list(
        self, kb_path: str | None = None, status: str | None = None
    ) -> dict:
        """列出 proposal 摘要（不返回 token signature）；可按状态过滤。"""
        from memoria.services.agent import proposals

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        try:
            rows = proposals.list_proposals(kb, status_filter=status)
        except proposals.ProposalStoreError as exc:
            return {"status": "error", "code": exc.code, "message": exc.message}
        return {"status": "ok", "proposals": rows}

    def agent_proposal_get(self, proposal_id: str, kb_path: str | None = None) -> dict:
        """读取单个 proposal + status（脱敏：不返回 approval signature）。"""
        from memoria.services.agent import proposals

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        try:
            proposal = proposals.load_proposal(kb, str(proposal_id or ""))
            status = proposals.load_status(kb, str(proposal_id or ""))
        except proposals.ProposalStoreError as exc:
            return {"status": "error", "code": exc.code, "message": exc.message}
        safe_status = dict(status)
        approval = safe_status.get("approval")
        if isinstance(approval, dict):
            approval = dict(approval)
            approval.pop("signature", None)
            safe_status["approval"] = approval
        return {"status": "ok", "proposal": proposal, "proposal_status": safe_status}

    # 兼容复数命名；语义与 agent_proposal_list 相同。
    def agent_proposals_list(
        self, kb_path: str | None = None, status: str | None = None
    ) -> dict:
        return self.agent_proposal_list(kb_path, status)

    def agent_proposal_approve(
        self,
        proposal_id: str,
        kb_path: str | None = None,
        approved_by: str | None = None,
        decision_id: str | None = None,
        ttl_s: int | None = None,
        actor_role: str = "presenter",
    ) -> dict:
        """PROPOSED → APPROVED；只有 human/presenter；agent 直调返回 GRAPH_WRITE_FORBIDDEN。"""
        from memoria.services.agent import proposals

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        try:
            return proposals.approve_proposal(
                kb,
                str(proposal_id or ""),
                approved_by=str(approved_by or "presenter"),
                decision_id=str(decision_id or ""),
                actor_role=actor_role,
                ttl_s=ttl_s,
            )
        except proposals.ProposalStoreError as exc:
            return {"status": "error", "code": exc.code, "message": exc.message}

    def agent_proposal_reject(
        self,
        proposal_id: str,
        kb_path: str | None = None,
        rejected_by: str | None = None,
        reason: str = "",
        decision_id: str | None = None,
        actor_role: str = "presenter",
    ) -> dict:
        """PROPOSED → REJECTED；只有 human/presenter；拒绝后无 token。"""
        from memoria.services.agent import proposals

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        try:
            return proposals.reject_proposal(
                kb,
                str(proposal_id or ""),
                rejected_by=str(rejected_by or "presenter"),
                reason=str(reason or ""),
                decision_id=decision_id,
                actor_role=actor_role,
            )
        except proposals.ProposalStoreError as exc:
            return {"status": "error", "code": exc.code, "message": exc.message}

    def agent_proposal_preflight(
        self,
        proposal_id: str,
        kb_path: str | None = None,
        actor_role: str = "presenter",
    ) -> dict:
        """APPROVED → PREFLIGHT_OK：重跑 validate/preview + G1–G10 可读门禁；不 backup/apply。"""
        from memoria.services.agent import proposals

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        try:
            return proposals.preflight_proposal(
                kb,
                str(proposal_id or ""),
                actor_role=actor_role,
                service=self._plan_service(kb),
            )
        except proposals.ProposalStoreError as exc:
            return {"status": "error", "code": exc.code, "message": exc.message}

    def agent_proposal_apply(
        self,
        proposal_id: str,
        kb_path: str | None = None,
        backup_root: str | None = None,
        actor_role: str = "presenter",
    ) -> dict:
        """WP4 writer RPC：仅 presenter/human 可调；内部唯一 writer 执行 apply。"""
        from memoria.services.agent import curation_writer

        if str(actor_role or "").strip().lower() not in {"human", "presenter"}:
            return {"status": "error", "code": "GRAPH_WRITE_FORBIDDEN", "message": "只有 presenter/human 可调用 writer RPC"}
        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        try:
            return curation_writer.apply_approved_proposal(
                kb,
                str(proposal_id or ""),
                backup_root=backup_root,
                actor_role=curation_writer.WRITER_ROLE,
            )
        except curation_writer.CurationWriterError as exc:
            return {"status": "error", "code": exc.code, "message": exc.message, "detail": exc.detail}

    def agent_proposal_undo(
        self,
        txid: str,
        kb_path: str | None = None,
        backup_root: str | None = None,
        actor_role: str = "presenter",
    ) -> dict:
        """WP4 writer RPC：仅 presenter/human 可调；undo 用外部 BEFORE 逐字节恢复。"""
        from memoria.services.agent import curation_writer

        if str(actor_role or "").strip().lower() not in {"human", "presenter"}:
            return {"status": "error", "code": "GRAPH_WRITE_FORBIDDEN", "message": "只有 presenter/human 可调用 writer RPC"}
        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        try:
            return curation_writer.undo_transaction(
                kb,
                str(txid or ""),
                backup_root=backup_root,
                actor_role=curation_writer.WRITER_ROLE,
            )
        except curation_writer.CurationWriterError as exc:
            return {"status": "error", "code": exc.code, "message": exc.message, "detail": exc.detail}

    def agent_curation_audit(self, kb_path: str | None = None, limit: int = 1000) -> dict:
        """只读 curation audit：返回 hash-chain 已验证的事件（不提供改写/删除）。"""
        from memoria.services.agent.audit import CurationAuditError, read_curation_events, verify_curation_chain

        kb = self._agent_kb(kb_path)
        if kb is None:
            return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
        try:
            verify = verify_curation_chain(kb)
            events = read_curation_events(kb)
        except CurationAuditError as exc:
            return {"status": "error", "code": exc.code, "message": exc.message}
        capped = events[-max(1, min(int(limit or 1000), 10000)):]
        return {"status": "ok", "verified": True, **verify, "events": capped, "path": str(kb)}

    # 兼容 audit 命名；语义与 agent_curation_audit 相同。
    def agent_proposal_audit(self, kb_path: str | None = None, limit: int = 1000) -> dict:
        return self.agent_curation_audit(kb_path, limit)

    # ── 版本更新（task-180；受「出网」开关控制，fail-open）─────────────────

    def get_update_state(self) -> dict:
        """更新页初始化：当前版本 / 出网开关 / 自动检查配置 / 上次检查缓存（**不发请求**）。"""
        from memoria.services import update as upd

        try:
            return upd.get_update_state()
        except Exception as e:  # noqa: BLE001 - 更新功能永不影响主功能
            return {"status": "error", "message": str(e)}

    def check_for_update(self, manual: bool = False) -> dict:
        """检查 GitHub Releases 最新版。出网关闭 ⇒ 返回 offline 且**不发任何请求**（fail-open）。"""
        from memoria.services import update as upd

        try:
            return upd.check_for_update(manual=bool(manual))
        except Exception as e:  # noqa: BLE001
            return {
                "status": "error",
                "code": "exception",
                "message": "检查失败，稍后再试",
                "detail": str(e)[:300],
            }

    def start_update_download(self, asset_name: str) -> dict:
        """后台下载 release 资产到 Downloads（默认 lite；full 由前端显式选择）。"""
        from memoria.services import update as upd

        try:
            return upd.start_update_download(str(asset_name or ""))
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "code": "exception", "message": str(e)[:300]}

    def get_update_download_status(self, job_id: str) -> dict:
        from memoria.services import update as upd

        try:
            return upd.get_update_download_status(str(job_id or ""))
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "code": "exception", "message": str(e)[:300]}

    def cancel_update_download(self, job_id: str) -> dict:
        from memoria.services import update as upd

        try:
            return upd.cancel_update_download(str(job_id or ""))
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "code": "exception", "message": str(e)[:300]}

    def open_update_folder(self) -> dict:
        """打开下载目录（只在用户主动点击时调用；不自动打开）。"""
        from memoria.services import update as upd

        try:
            return upd.open_download_folder()
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)[:300]}

    def prepare_auto_update(self, job_id: str) -> dict:
        """校验已完成的下载并写 job；不退出、不替换。"""
        from memoria.services import update_auto

        try:
            return update_auto.prepare_auto_update(str(job_id or ""))
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "code": "exception", "message": str(e)[:300]}

    def start_auto_update(self, job_id: str) -> dict:
        """启动 helper；返回后约 1 秒关闭窗口，helper 等进程退出再替换。"""
        from memoria.services import update_auto

        try:
            return update_auto.start_auto_update(str(job_id or ""))
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "code": "exception", "message": str(e)[:300]}

    def get_auto_update_result(self) -> dict:
        from memoria.services import update_auto

        try:
            return {"status": "ok", "result": update_auto.get_auto_update_result()}
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)[:300]}



# ── 写冲突保护（文件版本令牌）：import 刻意放在**文件末尾** —— 上方所有 `ui.py:<行>` 锚点
#    （docs 里引用的 384 / 647-684 / 769 / 867 / 1015-1454 等）因此零漂移。
#    口径见 `docs/design/agent-plugin-design.md §9`；实现见 `memoria/storage/file_version.py`。
from memoria.storage.file_version import guard_save, with_version  # noqa: E402


# ── 栈式撤销 / 重做（人 2026-09-21 定稿：「采用 stack 设计，这样可以 undo/redo」「撤销一步 / 重做一步」）──
# 三个新 RPC 用「**追加在文件末尾 + 运行期挂到 `UIAPI`**」的方式提供：
#   · 在类内插入会移动其后的所有行 ⇒ `ui.py:<行号>` 锚点漂移（docs 引用的最大行号是 `:1454`）;
#   · 模块加载**早于** `create_window()` 枚举 js_api 方法 ⇒ 这里挂上去的同样会被暴露给前端。
# 口径：**撤销一步** = 栈指针 −1（用该批 **pre-image** 写回）；**重做一步** = 指针 +1（用该批**写后镜像**）。


def _agent_step_impl(self, kb_path, session_id, direction: str) -> dict:
    """撤销 / 重做一步的公共实现（差别只在 backup 层用哪份镜像）。"""
    from memoria.services.agent.apply import recover_after_write
    from memoria.services.agent.backup import redo_step, undo_step

    kb = self._agent_kb(kb_path)
    if kb is None:
        return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
    sid = (session_id or "").strip()
    if not sid:
        return {"status": "error", "code": "no_session", "message": "需要 session_id（apply 的返回值里有）"}
    service = self._plan_service(kb)
    try:
        result = redo_step(kb, sid) if direction == "redo" else undo_step(kb, sid)
    except (OSError, ValueError) as e:
        return {"status": "error", "code": f"{direction}_failed", "message": str(e)}
    if result.get("status") == "ok":
        # 一致性恢复（与 apply / undo 同口径）：清解析缓存 + 全库校验，否则界面显示旧正文
        rels = [str(row.get("rel_path") or "") for row in (result.get("files") or []) if isinstance(row, dict)]
        result["recover"] = recover_after_write(kb, rels, service=service)
    return result


def _agent_plan_stack(self, kb_path: str | None = None, session_id: str | None = None) -> dict:
    """读**会话栈**现状（给对话栏顶部的写入状态栏）：

    `{status, cursor, position, total, can_undo, can_redo, steps:[{txid, ts, files, applied, current, has_after}]}`。
    `cursor = -1` 表示"全部已撤销"（回到对话起点）；`position = cursor + 1` 是给人看的位置（从 1 起）。
    """
    from memoria.services.agent.backup import stack_state

    kb = self._agent_kb(kb_path)
    if kb is None:
        return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
    sid = (session_id or "").strip()
    if not sid:
        return {"status": "error", "code": "no_session", "message": "需要 session_id"}
    return stack_state(kb, sid)


def _agent_plan_undo_step(self, kb_path: str | None = None, session_id: str | None = None) -> dict:
    """**撤销一步**（栈语义）：把栈指针那一批的 pre-image 写回，指针 −1。覆盖前自动兜底备份。"""
    return _agent_step_impl(self, kb_path, session_id, "undo")


def _agent_plan_redo(self, kb_path: str | None = None, session_id: str | None = None) -> dict:
    """**重做一步**（栈语义）：把指针 +1 那一批的**写后镜像**写回。没有写后镜像 ⇒ 如实回 `no_after`。"""
    return _agent_step_impl(self, kb_path, session_id, "redo")


# 挂到类上：模块加载时执行 ⇒ `create_window(js_api=UIAPI())` 枚举方法时已经可见
UIAPI.agent_plan_stack = _agent_plan_stack
UIAPI.agent_plan_undo_step = _agent_plan_undo_step
UIAPI.agent_plan_redo = _agent_plan_redo


# ── 审批档位（人 2026-09-22：「继续移植上游」⇒ 移植 `dsh-permission-presets` 的会话级档位）──
# 同样用「**追加在文件末尾 + 运行期挂到 `UIAPI`**」提供（口径见上方栈式撤销那一段注释）。
# 语义全在 `services/agent/permission_presets.py`（档位表 / 事件折叠 / 生效值 / 策略），本层只做
# 「读会话事件 → 视图」与「校验 → 落事件 / 写配置」的 RPC 适配。三档的**机器键**是稳定英文，
# 显示名走前端 i18n（后端中文名只作回退事实源）。


def _agent_permission_events(self, kb_path, session_id):
    """（内部）读某会话的**事件流**给档位折叠；库/会话缺失或非法 ⇒ `None`（回落默认档）。"""
    from memoria.services.agent.session.store import read_session

    kb = self._agent_kb(kb_path)
    sid = (session_id or "").strip()
    if not kb or not sid:
        return None
    try:
        return read_session(kb, sid)
    except (OSError, ValueError):
        return None


def _agent_permission_get(self, kb_path: str | None = None, session_id: str | None = None) -> dict:
    """读档位面：`{status, current, agent, default, options:[{value,name,description}]}`。

    `current` 可能是派生态 `custom`（当前旋钮不匹配任何档）：**可展示、不可切换**。
    没有会话（首次提问前）时 `current` = 该 agent 的默认档。
    """
    from memoria.services.agent import permission_presets as pp

    try:
        return {"status": "ok", **pp.state_view(_agent_permission_events(self, kb_path, session_id))}
    except Exception as e:  # noqa: BLE001 — 档位面读失败不该让面板崩
        return {"status": "error", "code": "permission_failed", "message": str(e)}


def _agent_permission_set_session(
    self, preset: str, kb_path: str | None = None, session_id: str | None = None
) -> dict:
    """切换**当前会话**的档位：落 `permission/preset` + 变化的 `approval/policy` 事件（可回放）。

    未知档 / 派生态 `custom` / 会话不存在一律拒（结构化错误，不抛）；切到已是生效档 ⇒ **不落任何事件**。
    """
    import os

    from memoria.services.agent import permission_presets as pp
    from memoria.services.agent.session.store import SessionStore, session_file

    kb = self._agent_kb(kb_path)
    sid = (session_id or "").strip()
    if not kb:
        return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
    if not sid:
        return {"status": "error", "code": "no_session", "message": "还没有会话（先提一个问题）"}
    name = str(preset or "").strip()
    if name not in pp.PRESETS:
        return {
            "status": "error",
            "code": "bad_preset",
            "message": f"未知审批档：{name!r}（可选：{', '.join(pp.PRESET_NAMES)}）",
        }
    try:
        if not os.path.isfile(session_file(kb, sid)):
            return {"status": "error", "code": "no_session", "message": f"会话不存在：{sid}"}
        session = SessionStore(kb, sid)
        pp.set_preset(session, name)
        session.flush()
    except (OSError, ValueError) as e:
        return {"status": "error", "code": "permission_failed", "message": str(e)}
    return {"status": "ok", **pp.state_view(session.events())}


def _agent_permission_set_default(self, preset: str, agent: str | None = None) -> dict:
    """改某 agent 的**默认档**（新会话用）：写 `config/agent.json: permission.<agent>`。

    只影响**以后新建**的会话；当前会话要立刻换档请用 `agent_permission_set_session`。
    """
    from memoria.services.agent import permission_presets as pp
    from memoria.services.agent.llm.config import PERMISSION_KEY, read_raw_config, save_config

    name = str(preset or "").strip()
    if name not in pp.PRESETS:
        return {
            "status": "error",
            "code": "bad_preset",
            "message": f"未知审批档：{name!r}（可选：{', '.join(pp.PRESET_NAMES)}）",
        }
    key = str(agent or "").strip() or pp.MAIN_AGENT
    try:
        raw = read_raw_config().get(PERMISSION_KEY)
        merged = dict(raw) if isinstance(raw, dict) else {}
        merged[key] = name
        save_config({PERMISSION_KEY: merged})
    except Exception as e:  # noqa: BLE001 — 配置层异常统一转结构化错误
        return {"status": "error", "code": "permission_failed", "message": str(e)}
    return {"status": "ok", **pp.state_view(None, key), "preset": name}


def _agent_approval_answer(self, call_id: str, outcome: str, kb_path: str | None = None) -> dict:
    """回填一次**逐条确认**的裁决：`outcome` ∈ `allowed-once` / `rejected` / `cancelled`。

    `unavailable` 不接受（那是"没有应答者"的内部终态，不是人能点的按钮）；未知 `call_id`
    或已处理的项 ⇒ `{status:"ok", answered:false}`（幂等，不抛）。
    """
    from memoria.services.agent import approval_bridge
    from memoria.services.agent.approvals import ApprovalOutcome

    kb = self._agent_kb(kb_path)
    if not kb:
        return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
    try:
        value = ApprovalOutcome(str(outcome or "").strip())
    except ValueError:
        return {"status": "error", "code": "bad_outcome", "message": f"未知裁决：{outcome!r}"}
    if value is ApprovalOutcome.UNAVAILABLE:
        return {"status": "error", "code": "bad_outcome", "message": "unavailable 不是可选裁决"}
    return {"status": "ok", "answered": approval_bridge.answer(kb, call_id, value)}


UIAPI.agent_permission_get = _agent_permission_get
UIAPI.agent_permission_set_session = _agent_permission_set_session
UIAPI.agent_permission_set_default = _agent_permission_set_default
UIAPI.agent_approval_answer = _agent_approval_answer


def _agent_question_answer(self, question_id: str, answers: Any = None, kb_path: str | None = None) -> dict:
    """回填一次**向用户提问**的作答（`ask_user_question` 的作答面；2026-09-23）。

    载荷 = 上游 `AskUserQuestionAnswerItem[]` 的 JSON 形态：`[{id, selected: [...], custom?}]`。
    前端传来的东西按**边界**校验一次（`id` 非空字符串、`selected` 是字符串数组、`custom` 可选字符串），
    不合格一律 `bad_field`、不静默丢字段 —— 答案是要回给模型的，缺字段比报错更糟。
    未知 `question_id` / 已回答过 ⇒ `{status:"ok", answered:false}`（幂等，不抛）。
    """
    from memoria.services.agent import approval_bridge

    kb = self._agent_kb(kb_path)
    if not kb:
        return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
    qid = str(question_id or "").strip()
    if not qid:
        return {"status": "error", "code": "bad_field", "message": "question_id 不能为空"}
    rows = answers if isinstance(answers, list) else []
    clean: list[dict] = []
    for row in rows:
        if not isinstance(row, dict):
            return {"status": "error", "code": "bad_field", "message": "answers 的每一项必须是对象"}
        item_id = str(row.get("id") or "").strip()
        if not item_id:
            return {"status": "error", "code": "bad_field", "message": "answers[].id 不能为空"}
        selected = row.get("selected")
        if selected is None:
            selected = []
        if not isinstance(selected, list) or any(not isinstance(value, str) for value in selected):
            return {"status": "error", "code": "bad_field", "message": "answers[].selected 必须是字符串数组"}
        item: dict = {"id": item_id, "selected": [str(value) for value in selected]}
        custom = row.get("custom")
        if custom is not None:
            item["custom"] = str(custom)
        clean.append(item)
    if not clean:
        return {"status": "error", "code": "bad_field", "message": "answers 不能为空"}
    return {"status": "ok", "answered": approval_bridge.answer_question(kb, qid, clean)}


UIAPI.agent_question_answer = _agent_question_answer


# ── 斜杠命令（2026-09-22；上游 `interaction/commands` 的最小面，见 `services/agent/commands.py`）──
# 追加在**文件末尾**并在此处挂到 `UIAPI` 上 ⇒ 上方既有 `<文件>:<行号>` 锚点零漂移（同上面四个 RPC）。
# **注意这里只有"列出"**：命令的**执行**走 `agent_ask_start` —— `ask()` 拿到整行后会先试命令、
# 命中就直接执行并回 `stop_reason:"command"`（上游同形：未命中即回 undefined、该行照旧交给模型）。


def _agent_command_list(self) -> dict:
    """列出可用斜杠命令：`{status:"ok", commands:[{name,description,input?{hint}}]}`（名字排序）。

    **纯只读**：不碰知识库、不建会话、不落任何事件 —— `command/run` / `command/done` 只在**执行**时落。
    """
    from memoria.services.agent import commands as commands_mod

    return {"status": "ok", "commands": commands_mod.default_registry().descriptors()}


UIAPI.agent_command_list = _agent_command_list


# ── 2026-09-22 追加：**能力插件网关**（"UIAPI 只加一个通用网关"，见 `dsh-agent-port.md §6.25`）──────
# 前端今天还没有插件面板，但契约要有一个**人可用的口岸**：列出声明的插件 + 本库启用位 + 装载告警，
# 并能做库级启停（写 `<库>/.memoria/agent/capabilities.json` 的 `enabled[]`）。
# 设计口径见 `docs/design/agent-plugin-design.md §1/§2`；接线实现见 `services/agent/plugins.py` 末尾「契约接线」。


def _agent_plugins(self, kb_path: str | None = None) -> dict:
    """列出**本库**的能力插件：声明（来源 / 动作类 / 权限 / 审批档）+ 启用位 + 装载告警与错误。

    `tool_ids` = **此刻生效**的能力动作类（闸就用它）；`plugins[].enabled` 与之对应 ——
    两者一起看才分得清"声明了但被库级关掉"和"压根没声明"。
    """
    from memoria.services.agent import plugins as plugins_mod

    kb = self._agent_kb(kb_path)
    if kb is None:
        return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
    active = plugins_mod.active_plugins(kb)
    raw = plugins_mod.load_declarations(
        kb, builtin_dir=plugins_mod.builtin_dir(), user_dir=plugins_mod.user_dir()
    )
    enabled_ids = {decl.id for decl in active.declarations}
    # 库级参数**不分启用与否都要回填**（2026-09-24 真机踩到）：此前只在启用的插件上带 `config`
    # ⇒ 插件被停用时面板拿到空 config，人在其中一个框里改一下、保存，另一个已存的键就被
    # "以空为底"覆盖丢掉了（库级参数的静默数据丢失）。工具面仍用 `active.configs`（只认启用者）。
    enablement = plugins_mod.kb_enablement(kb)
    return {
        "status": "ok",
        "registry_present": active.registry_present,
        "enforced": active.enforced,
        "registry_path": plugins_mod.kb_registry_path(kb),
        "tool_ids": sorted(active.tool_ids),
        "plugins": [
            {
                "id": decl.id,
                "name": decl.name,
                "source": decl.source,
                "enabled": decl.id in enabled_ids,
                "tools": [tool.tool_id for tool in decl.tools],
                "read": list(decl.read),
                "write": list(decl.write),
                "approval": dict(decl.approval),
                "writable": decl.writable,
                # 2026-09-24：库级参数（`config` 值位的第一例）与**该插件有哪些参数位** ——
                # 面板据此就地给出编辑框（当前只有 `web-fetch` 有 `allow`/`deny` 两个）。
                "config": dict((enablement.get(decl.id) or {}).get("config") or {}),
                "params": list(plugins_mod.PARAM_SCHEMAS.get(decl.id) or ()),
            }
            for decl in raw.declarations
        ],
        "warnings": [dict(item) for item in raw.warnings],
        "errors": [dict(item) for item in active.errors or raw.errors],
    }


def _agent_plugin_set(self, plugin_id: str, on: bool = True, kb_path: str | None = None, config: dict | None = None) -> dict:
    """库级启停一个能力插件（**条目存在即启用**）+ 可选写**库级参数**；返回写后**重算**的能力面。

    `config`（2026-09-24 起有第一例 schema，见 `plugins.PARAM_SCHEMAS`）：只有该插件**有参数位**时才接受；
    形状非法（未知键 / 域名写法坏）⇒ **拒写**并原样回 `bad_plugin_config` 与逐条 `issues`，不静默丢字段。
    `config=None` ⇒ 只改启用位、**不动**已存参数（面板的开关不该顺手清掉参数）。
    """
    from memoria.services.agent import plugins as plugins_mod

    kb = self._agent_kb(kb_path)
    if kb is None:
        return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
    pid = str(plugin_id or "").strip()
    if not pid:
        return {"status": "error", "code": "bad_field", "message": "plugin_id 不能为空"}
    existing = (plugins_mod.kb_enablement(kb).get(pid) or {}).get("config") or {}
    payload = existing if config is None else config
    result = plugins_mod.set_enabled(kb, pid, bool(on), payload)
    if isinstance(result, dict) and result.get("status") == "error":
        return result
    return _agent_plugins(self, kb)  # 直接调本函数（不是 `self._agent_plugins`：那是模块级函数，只挂在类上）


UIAPI.agent_plugins = _agent_plugins
UIAPI.agent_plugin_set = _agent_plugin_set


# ── 联网域名名单（2026-09-24；设计见 `docs/design/agent-capabilities.md §3.3`）──────────────
# 为什么单开一条 RPC 而不并进 `_agent_config_view()`：那份视图在 `ui.py` 中段（1155-1175），
# 往里加键会让**下方所有 `ui.py:<行号>` 锚点整体位移**；而本函数按既有惯例追加在文件末尾、
# 以模块级函数挂到类上 ⇒ 零漂移。前端读这条拿"现状 + **归一化结果**"（写错的写法一眼可见）。


def _agent_net_domains(self, kb_path: str | None = None) -> dict:
    """读「抓取域名名单」的**三层**：机器级 / 本库级 / **合并后**（面板据此回显，人一眼看出配没配上）。

    分层的理由与合并口径见 [agent-capabilities.md §3.3](../design/agent-capabilities.md) 与文件尾
    「出网原语目录 + 库级参数 schema」块：**机器级**是 `config/agent.json` 的两键（全局默认），
    **本库级**是能力插件 `web-fetch.config`（逐库可不同），**合并后**才是抓取时真正生效的那一套
    —— `deny` 并集、`allow` 交集 ⇒ **库级只能收紧**。

    返回 `{status, allow, deny, allow_rules[], deny_rules[], ignored:{allow,deny},
    kb:{on, allow[], deny[]}, merged:{allow[], deny[]}, capability:{enforced, fetch_enabled,
    search_enabled, registry_present}, code}`；解析口径 = `services/agent/web.py::parse_domains()`。
    """
    from memoria.services.agent import plugins as plugins_mod
    from memoria.services.agent import web as web_mod
    from memoria.services.agent.llm import load_config

    try:
        config = load_config()
    except Exception as exc:  # noqa: BLE001 —— 配置读不到也要让设置页可用
        return {"status": "error", "code": "config_error", "message": str(exc)}
    allow = getattr(config, "fetch_allow_domains", "") or ""
    deny = getattr(config, "fetch_deny_domains", "") or ""
    allow_rules = web_mod.parse_domains(allow)
    deny_rules = web_mod.parse_domains(deny)

    kb = self._agent_kb(kb_path)
    entry = (plugins_mod.kb_enablement(kb).get("web-fetch") or {}) if kb else {}
    kb_config = entry.get("config") or {}
    kb_allow = [str(item) for item in (kb_config.get("allow") or [])]
    kb_deny = [str(item) for item in (kb_config.get("deny") or [])]
    merged_allow, merged_deny = web_mod.merge_domain_rules(allow, deny, kb_allow, kb_deny)

    capability: dict[str, Any] = {"enforced": False, "registry_present": False, "fetch_enabled": True, "search_enabled": True}
    if kb:
        try:
            active = plugins_mod.active_plugins(kb)
            capability = {
                "enforced": bool(active.enforced),
                "registry_present": bool(active.registry_present),
                "fetch_enabled": ("net.fetch" in active.tool_ids) or not active.enforced,
                "search_enabled": ("net.search" in active.tool_ids) or not active.enforced,
            }
        except Exception as exc:  # noqa: BLE001 —— 能力面读不到不该让设置页瘫掉
            capability["error"] = str(exc)

    return {
        "status": "ok",
        "allow": allow,
        "deny": deny,
        "allow_rules": list(allow_rules),
        "deny_rules": list(deny_rules),
        "ignored": {"allow": _raw_rule_count(allow) - len(allow_rules), "deny": _raw_rule_count(deny) - len(deny_rules)},
        "kb": {"present": bool(entry), "on": bool(entry.get("on", False)), "allow": kb_allow, "deny": kb_deny},
        "merged": {"allow": list(merged_allow), "deny": list(merged_deny)},
        "capability": capability,
        "code": web_mod.CODE_BLOCKED_DOMAIN,
    }


def _raw_rule_count(value: str) -> int:
    """用户那一行里"看起来有 N 条"的计数（与 `parse_domains()` 用同一套分隔符）。"""
    import re

    return len([item for item in re.split(r"[,;，；、\s]+", str(value or "")) if item.strip()])


UIAPI.agent_net_domains = _agent_net_domains


# ── 导航模型落盘（2026-09-24 追加；设计见 `docs/design/preview-render-pipeline.md` §3.5 / §3.6）────────
# 前端「导航预测器」（`js/nav-predictor.js`）把**用户发起的跨文件跳转**记成一行 JSONL，追加到这里；
# 载入时整份读回、逐行重放。**只用两条 RPC、且路径写死**（不收任何路径参数）⇒ 没有目录穿越面：
#   · 落点固定 `<kb>/.memoria/cache/nav/transitions.jsonl` —— `.memoria/cache/**` 在 `AGENTS.md §1` 里
#     明确是**可再生缓存**（不作事实源、不进 manifest/sidecar、不被 `validate_kb` 审计）；
#   · 为什么不用现成的 `write_map_log`：那条只追加、且语义是"映射调试日志"；这里需要**重写模式**
#     （紧凑化时重写整份），两件事混在一条 RPC 里会让两边都别扭；
#   · 为什么不让前端直接拼路径落盘：前端不该拿到写盘能力（与 AG59 脚本工作区同一条纪律）。
# 上限两道：单次写入 ≤ `_NAV_LOG_MAX_WRITE_BYTES`；追加模式下累计超过 `_NAV_LOG_MAX_BYTES` ⇒
# 明确回 `nav_log_too_large`（让前端去紧凑化重写，而不是我们偷偷丢数据或无限膨胀）。

_NAV_LOG_REL = ".memoria/cache/nav/transitions.jsonl"
_NAV_LOG_MAX_BYTES = 8 * 1024 * 1024
_NAV_LOG_MAX_WRITE_BYTES = 2 * 1024 * 1024


def _nav_log_path(self) -> str | None:
    """当前库的导航日志绝对路径（没开库 ⇒ None）。"""
    import os

    kb = getattr(self._svc, "kb_path", None)
    if not kb:
        return None
    return os.path.join(kb, _NAV_LOG_REL.replace("/", os.sep))


def _nav_model_read(self) -> dict:
    """整份读回导航日志（不存在 ⇒ 空串，不报错 —— 首次使用就是这个状态）。"""
    import os

    full = _nav_log_path(self)
    if not full:
        return {"status": "error", "code": "no_kb", "message": "未打开知识库"}
    try:
        if not os.path.isfile(full):
            return {"status": "ok", "text": "", "bytes": 0}
        size = os.path.getsize(full)
        with open(full, encoding="utf-8") as fh:
            text = fh.read()
        return {"status": "ok", "text": text, "bytes": size}
    except Exception as e:  # noqa: BLE001 —— 读不到就是"没有模型"，不该让前端崩
        return {"status": "error", "code": "nav_log_unreadable", "message": str(e)}


def _nav_model_write(self, text: str, append: bool = True) -> dict:
    """写入导航日志：`append=True` 追加（默认），`False` 重写整份（紧凑化用）。"""
    import os

    full = _nav_log_path(self)
    if not full:
        return {"status": "error", "code": "no_kb", "message": "未打开知识库"}
    body = text if isinstance(text, str) else ""
    if len(body.encode("utf-8")) > _NAV_LOG_MAX_WRITE_BYTES:
        return {"status": "error", "code": "nav_log_too_large", "message": "单次写入超过 2 MiB"}
    try:
        os.makedirs(os.path.dirname(full), exist_ok=True)
        if append:
            size = os.path.getsize(full) if os.path.isfile(full) else 0
            if size + len(body.encode("utf-8")) > _NAV_LOG_MAX_BYTES:
                return {"status": "error", "code": "nav_log_too_large", "message": "追加后会超过 8 MiB"}
            with open(full, "a", encoding="utf-8") as fh:
                fh.write(body)
        else:
            with open(full, "w", encoding="utf-8") as fh:
                fh.write(body)
        return {"status": "ok", "bytes": os.path.getsize(full)}
    except Exception as e:  # noqa: BLE001
        return {"status": "error", "code": "nav_log_unwritable", "message": str(e)}


UIAPI.nav_model_read = _nav_model_read
UIAPI.nav_model_write = _nav_model_write


# ── 第二期（附录 Z.4.2）：消息代码块「运行」的两条 RPC ──────────────────────────────
# `agent_exec_start` 提交一次「运行」作业（后台过审 + 执行，审计 `source="user"`）；`agent_exec_poll`
# 轮询状态、待批项与结果。**与 ask 面同构但独立**：独立线程池 ⇒ 人在读答案时也能点运行（不争单飞）。
# 审批同口径（Z.11 Q6）：`agent_exec_start` 只提交，确认卡由轮询载荷 `pending_approvals` 呈现、
# 由既有 `agent_approval_answer` 回填；拒绝 / 超时 / 无应答 ⇒ `registry.invoke()` 于分发前收敛为
# `DENIED`，**工具体根本不被调用 ⇒ 绝不启动进程**（`approval_bridge` 四条关闭路径）。
# 本块**追加在文件末尾** ⇒ 上方所有 `<文件>:<行号>` 锚点零漂移。


def _agent_exec_start(
    self,
    shell: str,
    command: str,
    description: str = "",
    workdir: str | None = None,
    timeout_ms: float | None = None,
    session_id: str | None = None,
    kb_path: str | None = None,
) -> dict:
    """提交一次「人点运行」：`{status:"ok", job_id}` 或结构化错误（**不阻塞** RPC 线程）。

    `shell` ∈ `pwsh` / `cmd`（前端只在 ```powershell / ```pwsh / ```cmd 代码块上给按钮）；
    `session_id` 供审批档解析（与 agent 同口径，见 `ask_stream._exec_policy`）。
    """
    from memoria.services.agent.ask_stream import get_exec_jobs

    kb = self._agent_kb(kb_path)
    if kb is None:
        return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
    return get_exec_jobs().start(
        kb,
        shell=shell,
        command=command,
        description=description,
        workdir=workdir,
        timeout_ms=timeout_ms,
        session_id=session_id,
    )


def _agent_exec_poll(self, job_id: str) -> dict:
    """轮询一次「运行」作业：`{status, text, error, code, pending_approvals, pending_questions, …}`。

    未知 job ⇒ `unknown_job`（与 ask 面同口径）。`status` ∈ `running` / `done` / `error`；
    `text` 是**过审后**执行结果经 `_render_exec_result` 的人读文本（含退出码 / 耗时 / 截断 / stdout / stderr）。
    """
    from memoria.services.agent.ask_stream import get_exec_jobs

    return get_exec_jobs().poll(job_id)


UIAPI.agent_exec_start = _agent_exec_start
UIAPI.agent_exec_poll = _agent_exec_poll


# ── R3a：复习界面（模态弹窗）的两条 UI RPC（**人驱动 · 免审批**）─────────────────────────────
# 口径（R3a-2.5 拍板）：审批门是防"**模型不可信**"；按按钮的是**人**、且正看着卡面 ⇒ 人驱动的
# 评分**免逐次审批**。**具体做法**：这两条**不注册成工具**（不进 `KB_TOOL_NAMES` / `ToolRegistry`），
# 只在 `UIAPI` 上追加方法 ⇒ agent 的工具分发（`ToolRegistry.invoke()` 按**注册名**解析）**根本取不到
# 它们**；agent 仍只能走 `review_grade` 工具（`read_only=False` ⇒ 逐次审批）。两条 RPC 内部**直接复用**
# `services/agent/tools/kb.py` 的领域实现（同一份 fsrs 逻辑，**没有第二条算法路径**），不经注册表、不弹审批；
# 写路径**仍**做**写前备份 + 可撤销 + 审计**（与 `_review_commit` 同口径，复用 `services/agent/backup.py`）。
# 返回里的 `category` 供前端做失败分类（`unavailable`/`load_failed` ⇒ 提示；`unreviewable` ⇒ 跳过不重试；
# `temporary` ⇒ 队尾重试一次），口径见 `docs/design/preview-render-refactor.md` 附 R3a-2.2。
# **本块追加在文件末尾** ⇒ 上方所有 `<文件>:<行号>` 锚点零漂移。

#: UI 复习评分的会话 id（备份/审计落这里；`[A-Za-z0-9][A-Za-z0-9._-]{0,127}` 合法）。
REVIEW_UI_SESSION_ID = "ui-review"


def _review_ui_error(code: str, message: str, category: str) -> dict:
    return {"status": "error", "code": code, "message": message, "category": category}


def _review_ui_due(self, date: str | None = None, kb_path: str | None = None) -> dict:
    """取今日到期清单（**只读**）：复用 `_review_due_list` 的领域实现（内部走该库 `fsrs.py due`）。

    成功 ⇒ **整个 dict 即 `review_due_list` 的 JSON 载荷**（`{date, due, count, filtered_disabled, cards, status:"ok"}`），但 `cards` 已**剔除答案字段**（`answer`/`accept`/`explain`，见 `_review_ui_hide_answers`；`options` 保留）。
    失败 ⇒ 结构化错误（`category="unavailable"` 无库 / `"load_failed"` 工具不可用或数据非法）。
    """
    import json as _json

    from memoria.services.agent.tools.kb import _review_due_list

    kb = self._agent_kb(kb_path)
    if kb is None:
        return _review_ui_error("no_kb", "请先打开知识库", "unavailable")
    args: dict = {}
    if isinstance(date, str) and date.strip():
        args["date"] = date.strip()
    out = _review_due_list(kb, None, args)
    if out.error:
        return _review_ui_error(out.code or "review_failed", str(out.text), "load_failed")
    try:
        payload = _json.loads(out.text)
    except (TypeError, ValueError):
        return _review_ui_error("bad_payload", "复习数据解析失败（fsrs.py 未返回合法 JSON）", "load_failed")
    if not isinstance(payload, dict):
        return _review_ui_error("bad_payload", "复习数据格式非法", "load_failed")
    payload = _review_ui_attach_feedback(payload, kb)
    return payload


def _review_ui_grade(
    self,
    card_id: str,
    grade: int,
    date: str | None = None,
    kb_path: str | None = None,
) -> dict:
    """给一张卡评分 1..4（**人驱动 · 免审批**；写前备份 + 可撤销 + 审计）。

    先做与 `review_grade` 工具**同源**的 `_review_grade_precheck`（卡不存在 / 被禁 / cards.json 结构非法
    ⇒ `category="unreviewable"`，前端跳过不重试）；再过 **写前备份**（`snapshot_pre_images`）→ 复用
    `_review_grade`（内部走该库 `fsrs.py grade`）→ 成功则**记写后哈希 + 压撤销栈 + 审计**（同 `_review_commit`）。
    评分写失败（只读 / 解释器不可用 / 结果不明）⇒ `category="temporary"`，前端**队尾重试一次**（评分幂等）。
    """
    import time

    from memoria.services.agent import backup
    from memoria.services.agent.tools.kb import (
        REVIEW_PROGRESS_REL,
        _next_txid,
        _review_audit,
        _review_grade,
        _review_grade_precheck,
    )

    kb = self._agent_kb(kb_path)
    if kb is None:
        return _review_ui_error("no_kb", "请先打开知识库", "unavailable")
    cid = str(card_id or "").strip()
    if not cid:
        return _review_ui_error("bad_args", "card_id 不能为空", "unreviewable")
    if grade not in (1, 2, 3, 4):
        return _review_ui_error("bad_args", "grade 须为 1（Again）/ 2（Hard）/ 3（Good）/ 4（Easy）", "unreviewable")
    problem = _review_grade_precheck(kb, cid)
    if problem is not None:
        return _review_ui_error("unreviewable", problem, "unreviewable")

    sid = REVIEW_UI_SESSION_ID
    txid = _next_txid(kb, sid, time.gmtime())
    snap = backup.snapshot_pre_images(kb, sid, txid, [REVIEW_PROGRESS_REL], tool_id="review.grade.ui")
    if snap.get("status") != "ok":
        return _review_ui_error(snap.get("code") or "backup_failed", snap.get("message") or "写前备份失败", "temporary")

    args: dict = {"card_id": cid, "grade": int(grade)}
    if isinstance(date, str) and date.strip():
        args["date"] = date.strip()
    out = _review_grade(kb, sid, args)
    if out.error:
        return _review_ui_error(out.code or "grade_failed", str(out.text), "temporary")

    warnings: list[str] = []
    post = backup.record_post_images(kb, sid, txid)
    if post.get("status") != "ok":
        warnings.append("写后哈希记录失败（该批撤销会走未校验分支）")
    if backup.push_stack(kb, sid, txid).get("status") != "ok":
        warnings.append("压入撤销栈失败（仍可用 txid 直接撤销）")
    backup.trim_backups(kb, sid)
    _review_audit(kb, sid, "review.grade.ui", REVIEW_PROGRESS_REL, {"txid": txid, "card_id": cid, "grade": int(grade)})
    return {
        "status": "ok",
        "txid": txid,
        "session_id": sid,
        "card_id": cid,
        "grade": int(grade),
        "warnings": warnings,
    }


UIAPI.review_due_start = _review_ui_due
UIAPI.review_grade_one = _review_ui_grade


# ── R4.2（2026-10-11）：**答案隔离 + 后端判分** ────────────────────────────────────
# 人已批准规则：**答案不回前端**（取卡路径逐卡剔除 `answer`/`accept`/`explain`），判分放**后端**
# （`auto`：精确匹配或 `accept` 白名单命中）或**交 agent**（`judge: agent`）。**后端就剔除**，
# 不依赖"前端不渲染"这种隐性契约。agent 的**工具** `review_due_list` **继续回答案**（agent 是判分方）。
# **R4 P1（2026-10-12）语义变化**：`review_submit_one` **不再是只读** —— 判分后追加写一条作答记录到
# `<kb>/.memoria/agent/review/attempts.jsonl`（`_review_append_attempt`）。它**仍不写** `cards.json`/
# `progress.json`（学习进度照旧只由 `review_grade_one` 改），故**作答记录无撤销**（append-only 记录，
# 撤销一条作答无意义；进度仍可撤销）。本块追加在文件末尾 ⇒ 上方所有 `<文件>:<行号>` 锚点零漂移。

#: UI 取卡路径**不回前端**的答案字段（唯一被藏的三键；`options` 选项文本保留 ⇒ mcq 可作答）。
_REVIEW_UI_HIDDEN_KEYS: tuple[str, ...] = ("answer", "accept", "explain")


def _review_ui_hide_answers(payload: dict) -> dict:
    """`review_due_start` 的**答案隔离**：逐卡 `pop` 掉 `answer`/`accept`/`explain`，`cloze` 卡另挖空 `front`/`back` 里的答案；其余字段（含 `options`）原样。"""
    cards = payload.get("cards")
    if isinstance(cards, list):
        for card in cards:
            if isinstance(card, dict):
                for key in _REVIEW_UI_HIDDEN_KEYS: card.pop(key, None)
                _review_ui_blank_cloze_card(card)
    payload["status"] = "ok"
    return payload


def _review_ui_submit_one(
    self,
    card_id: str,
    choice: str | None = None,
    text: str | None = None,
    date: str | None = None,
    kb_path: str | None = None,
    elapsed_ms: int | float | None = None,
) -> dict:
    """UI 专用**后端判分 + 作答记录**入口：`auto` 卡当场判对错，`agent`/`self` 卡回 `unjudged`。

    - `mcq` ⇒ 传 `choice`（选项文本），与卡面 `answer` **逐字精确匹配**；
    - 带 `answer`/`accept` 的 `gapfill`/`cloze` / `short`/`produce` ⇒ 传 `text`，**逐字精确匹配** `answer`
      或命中 `accept` 白名单（`short`/`produce` 为 `judge: agent` ⇒ 不在此判，见下）；
    - **不做模糊匹配 / 词形 / 大小写归一化**（人已拍板：那部分交 agent 判）；`date` 仅为留痕（也写进记录）；
    - `judge` 为 `agent`/`self` ⇒ `verdict="unjudged"`（不在此判，交 agent 或自评）；
    - **不只是只读**（R4 P1 起语义变化）：判分后**追加**写一条作答记录到 `.memoria/agent/review/attempts.jsonl`
      （`_review_append_attempt`；`elapsed_ms` 由前端自测、后端兜底校验，非法 ⇒ null）；它**仍不写**
      `cards.json`/`progress.json` ⇒ 学习进度照旧只由 `review_grade_one` 改（**作答记录不做撤销**，见块注）；
    - **落盘失败** ⇒ 结构化错误（`code="record_failed"`，`category="temporary"`）⇒ 界面如实显示失败，
      **不假装已记录**（沿用"不做乐观更新"红线）；
    - `answer`/`explain` **只在判分之后**（本调用返回里）揭晓；`unjudged` 不揭晓。
    """
    from memoria.services.agent.tools.kb import (
        REVIEW_ATTEMPTS_REL,
        REVIEW_CARDS_REL,
        _review_append_attempt,
        _review_audit,
        _review_derive_judge,
        _review_load_json,
        _review_normalize_elapsed, _review_auto_rating,
    )

    kb = self._agent_kb(kb_path)
    if kb is None:
        return _review_ui_error("no_kb", "请先打开知识库", "unavailable")
    cid = str(card_id or "").strip()
    if not cid:
        return _review_ui_error("bad_args", "card_id 不能为空", "unreviewable")
    data, err = _review_load_json(kb, REVIEW_CARDS_REL)
    if err is not None:
        return _review_ui_error("load_failed", f"cards.json 读取失败：{err}", "load_failed")
    if not isinstance(data, dict) or not isinstance(data.get("cards"), list):
        return _review_ui_error("bad_payload", "cards.json 不存在或结构非法", "load_failed")
    card = next((c for c in data["cards"] if isinstance(c, dict) and c.get("card_id") == cid), None)
    if card is None:
        return _review_ui_error("unreviewable", f"卡片 {cid} 不在 cards.json 中（疑似拼错的 card_id）", "unreviewable")
    ctype = str(card.get("type") or "")
    judge = card.get("judge") or _review_derive_judge(ctype, card)
    submitted = choice if ctype == "mcq" else text
    submitted = submitted if isinstance(submitted, str) else ""
    out: dict = {"status": "ok", "card_id": cid, "judge": str(judge)}
    if judge == "auto":
        answer = card.get("answer")
        accept = card.get("accept")
        correct = (isinstance(answer, str) and submitted == answer) or (
            isinstance(accept, list) and submitted in accept
        )
        out["verdict"] = "correct" if correct else "wrong"
        # R4-3 v1 收尾：auto 卡自适应折算 1-4（对错 + 作答时长），前端据此**自动落调度**、不再显示 1-4。
        out["rating"] = _review_auto_rating(kb, ctype, out["verdict"], elapsed_ms)
        if isinstance(answer, str):
            out["answer"] = answer
        explain = card.get("explain")
        if isinstance(explain, str):
            out["explain"] = explain
    else:
        out["verdict"] = "unjudged"

    # R4 P1：判分后**追加**一条作答记录（**只由本 UI 路径写**；失败即报错，不假装已记录）
    try:
        _review_append_attempt(
            kb,
            card_id=cid,
            ctype=ctype,
            judge=str(judge),
            input_value=submitted,
            verdict=out["verdict"],
            elapsed_ms=elapsed_ms,
            date=date,
        )
    except OSError as exc:
        return _review_ui_error("record_failed", f"作答记录落盘失败：{exc}", "temporary")
    out["recorded"] = True
    _review_audit(
        kb,
        REVIEW_UI_SESSION_ID,
        "review.attempt.ui",
        REVIEW_ATTEMPTS_REL,
        {"card_id": cid, "verdict": out["verdict"], "elapsed_ms": _review_normalize_elapsed(elapsed_ms)},
    )
    return out


UIAPI.review_submit_one = _review_ui_submit_one


# ── R4.2 收尾（2026-10-11）：**cloze 答案隔离**（补 `front`/`back` 漏洞）────────────────
# 漏洞：cloze 卡的答案天然写在 `front` 的挖空标记里（`{{c1::答案}}`）；R4.2 原先只删 `answer`/`accept`/
# `explain`，`front`/`back` 原样回前端 ⇒ 网络响应里能搜到答案（"答案不回前端"对 cloze 不成立）。
# 修法：`cloze` 卡（或 front 含挖空标记的卡）把 `front` 里 `{{cN::答案}}` 挖空成 `{{cN::}}` —— **保留标记
# 与编号**（界面 `review-modal.js` 靠它定位挖空、渲染 `.-review-blank`）；`back` 按 schema 是**完整原文**
# （含明文答案，非挖空标记，纯"挖空标记"规则对它无效），且界面渲染 cloze **只用 `front`**（见
# `review-modal.js` `faceSource`）⇒ 把 `back` **整键剔除**（同"答案不回前端"的隐藏口径）。判分揭晓仍走
# `review_submit_one`（读**未改**的 cards.json）⇒ 判分后仍能拿到 `answer`/`explain`。`gapfill`/`mcq` 的
# 答案在 `answer` 字段（已剔除），**不动**。本块追加在文件末尾 ⇒ 上方所有 `<文件>:<行号>` 锚点零漂移。


def _review_ui_blank_cloze(text):
    """把 cloze 文本里 `{{cN::答案}}` 挖空成 `{{cN::}}`（**保留标记与编号**，界面据此定位挖空）；
    对不含 `::` 的 `{{cN}}` 原样保留；非字符串原样返回。用非贪婪 `[\\s\\S]*?` 兼容跨行与多空挖空。"""
    import re

    if not isinstance(text, str):
        return text
    return re.sub(r"\{\{(c\d+)::[\s\S]*?\}\}", lambda m: "{{%s::}}" % m.group(1), text)


def _review_ui_blank_cloze_card(card: dict) -> None:
    """`cloze` 卡（或 `front` 含挖空标记的卡）：`front` 挖空答案（保留 `{{cN::}}` 供界面定位挖空）；
    `back`（schema 定义 = 完整原文，含明文答案）**整键剔除** ⇒ 不回前端。其余类型的卡**不动**。"""
    import re

    front = card.get("front")
    is_cloze = str(card.get("type") or "") == "cloze" or (
        isinstance(front, str) and re.search(r"\{\{c\d+::", front) is not None
    )
    if is_cloze:
        card["front"] = _review_ui_blank_cloze(front)
        card.pop("back", None)


# ── R4.3 收尾（2026-10-11）：**按需揭晓入口**（修 `judge:self` cloze 翻面看不到答案的回归）─────────
# 回归：`judge:self` 的 cloze **没有 `answer`/`accept`** ⇒ 答案**只**在 `front` 的 `{{cN::答案}}` 里；
# R4.2 收尾把 `front` 挖空（`{{cN::}}`）⇒ 界面翻面靠**回填 token 文本** ⇒ 一片空白。
# 修法（人已拍板 方案 B）：新增 **UI 专用 · 只读** 揭晓入口 `review_reveal_one`：用户**主动要揭晓**
# 时才把**完整卡面**（`cards.json` 原样读，**不挖空、不剔 back**；`answer`/`accept`/`explain` 有则一并回）
# 送前端。**只挂 `UIAPI`、不注册为工具**（agent 取不到 ⇒ 保持"agent 是判分方、UI 是答题方"的分层）。
# 前端 `review-modal.js` **只对 cloze 卡 · 翻面时**调（每卡一次缓存）；`auto` 卡揭晓仍走 `review_submit_one`。
# 本块追加在文件末尾 ⇒ 上方所有 `<文件>:<行号>` 锚点零漂移。


def _review_ui_reveal(
    self,
    card_id: str,
    date: str | None = None,
    kb_path: str | None = None,
) -> dict:
    """UI 专用**按需揭晓**入口（**只读**）：从 `cards.json` **原样读**该卡的完整卡面送前端。

    - 返回 `{status:"ok", card_id, front, back, answer?, accept?, explain?}`：`front`/`back` **原样**
      （不挖空、不剔 `back`，含 `{{cN::答案}}` 明文）；`answer`/`accept`/`explain` 有则一并回（不裁剪）；
    - **只对 cloze 卡 · 用户翻面时**调（`auto` 卡揭晓仍走 `review_submit_one`；`basic`/`reverse`/`short`/
      `produce` 的 `back` 本就到前端 ⇒ 不调本入口）；
    - **只读**：不写 `cards.json` / `progress.json` / `attempts.jsonl`（本入口**纯读**，与 `review_submit_one`
      不同 —— 后者 R4 P1 起会追加写 `attempts.jsonl`）；`date` 仅为将来留痕，不参与；
    - `card_id` 未找到 ⇒ 结构化错误（`category="unreviewable"`，**不静默**、不伪造空卡面）。
    """
    from memoria.services.agent.tools.kb import (
        REVIEW_CARDS_REL,
        _review_load_json,
    )

    kb = self._agent_kb(kb_path)
    if kb is None:
        return _review_ui_error("no_kb", "请先打开知识库", "unavailable")
    cid = str(card_id or "").strip()
    if not cid:
        return _review_ui_error("bad_args", "card_id 不能为空", "unreviewable")
    data, err = _review_load_json(kb, REVIEW_CARDS_REL)
    if err is not None:
        return _review_ui_error("load_failed", f"cards.json 读取失败：{err}", "load_failed")
    if not isinstance(data, dict) or not isinstance(data.get("cards"), list):
        return _review_ui_error("bad_payload", "cards.json 不存在或结构非法", "load_failed")
    card = next((c for c in data["cards"] if isinstance(c, dict) and c.get("card_id") == cid), None)
    if card is None:
        return _review_ui_error("unreviewable", f"卡片 {cid} 不在 cards.json 中（疑似拼错的 card_id）", "unreviewable")
    out: dict = {"status": "ok", "card_id": cid, "front": card.get("front"), "back": card.get("back")}
    for key in ("answer", "accept", "explain"):
        if key in card:
            out[key] = card[key]
    return out


UIAPI.review_reveal_one = _review_ui_reveal


# ── R4 P2（2026-10-12）：**把该卡最近一条反馈带回取卡响应**（只读）──────────────────────────
# 设计见 `docs/design/preview-render-refactor.md` 附 R4（P2：feedback 写回卡面）。**选择在既有 RPC
# `review_due_start` 的返回里带反馈**（不新增 RPC、不新增事实源）—— 理由：① 它**已经**一次性返回本次复习
# 全部卡面，前端渲染卡面即用它 ⇒ 反馈与卡面**同一份载荷**、无需第二次往返；② 覆盖**所有题型的卡**
# （mcq/short/produce/… 都在这里），而 `review_reveal_one` **只对 cloze 卡翻面时**才调（覆盖不全）。
# **只读**：读 `attempts.jsonl`（`_review_load_attempts`）按 card_id 取「最近一条 `kind:"feedback"`」挂到卡上；
# 旧记录（无 `kind`）按 `answer` 计（`_review_record_kind`）⇒ **不会被误当反馈显示**。数据源只有这一份文件。

def _review_ui_attach_feedback(payload: dict, kb_path: str) -> dict:
    """取卡载荷：先做**答案隔离**，再把每张卡的「最近一条 feedback」挂成 `card["feedback"]`（**只读**）。

    - 先 `_review_ui_hide_answers(payload)`（答案隔离照旧，`options` 保留）；
    - 再读 `.memoria/agent/review/attempts.jsonl`，只取 `kind=="feedback"` 的记录（`_review_record_kind`），
      按 `card_id` 留**最后一条**（文件顺序 = 时间顺序）⇒ 挂 `card["feedback"] = {feedback, verdict?, score?, ts?, attempt_id?}`；
    - 无反馈的卡**不加该键**（前端据此不显示该块）；读失败/文件不存在 ⇒ 只是没有反馈（**不报错、不影响取卡**）。
    """
    from memoria.services.agent.tools.kb import (
        _review_load_attempts,
        _review_record_kind,
    )

    payload = _review_ui_hide_answers(payload)
    cards = payload.get("cards")
    if not isinstance(cards, list):
        return payload
    latest: dict[str, dict] = {}
    try:
        rows, _invalid = _review_load_attempts(kb_path)
    except OSError:
        rows = []
    for row in rows:
        if not isinstance(row, dict) or _review_record_kind(row) != "feedback":
            continue
        cid = str(row.get("card_id") or "")
        if cid:
            latest[cid] = row  # 文件顺序 ⇒ 后到覆盖 ⇒ 留下最近一条
    for card in cards:
        if not isinstance(card, dict):
            continue
        fb = latest.get(str(card.get("card_id") or ""))
        if fb is None:
            continue
        card["feedback"] = {k: fb[k] for k in ("feedback", "verdict", "score", "ts", "attempt_id") if k in fb}
    return payload


# ── R4-3 v1（2026-10-12）：悬浮卡取卡面 ─────────────────────────────────────────
# 悬浮卡就地作答需要**单张卡**的隔离卡面；复用 `_review_ui_attach_feedback`（内部先 `_review_ui_hide_answers`
# 剔答案 + cloze 挖空，再挂最近一条反馈）⇒ 与模态 `review_due_start` **同一条隔离点、不新增泄题面**。
# 只读（不写任何 `review/**`）。本块追加在文件末尾 ⇒ 上方所有 `<文件>:<行号>` 锚点零漂移。

def _review_ui_summon_card(self, card_id: str, kb_path: str | None = None) -> dict:
    """取**单张卡**的隔离卡面（悬浮卡就地作答用）。复用 `review_due_start` 同一条答案隔离 + 反馈挂载；只读。"""
    from memoria.services.agent.tools.kb import REVIEW_CARDS_REL, _review_load_json

    kb = self._agent_kb(kb_path)
    if kb is None:
        return _review_ui_error("no_kb", "请先打开知识库", "unavailable")
    cid = str(card_id or "").strip()
    if not cid:
        return _review_ui_error("bad_args", "card_id 不能为空", "unreviewable")
    data, err = _review_load_json(kb, REVIEW_CARDS_REL)
    if err is not None:
        return _review_ui_error("load_failed", f"cards.json 读取失败：{err}", "load_failed")
    if not isinstance(data, dict) or not isinstance(data.get("cards"), list):
        return _review_ui_error("load_failed", "cards.json 不存在或结构非法", "load_failed")
    card = next((c for c in data["cards"] if isinstance(c, dict) and c.get("card_id") == cid), None)
    if card is None:
        return _review_ui_error("unreviewable", f"卡片 {cid} 不在 cards.json 中", "unreviewable")
    payload = _review_ui_attach_feedback({"cards": [dict(card)]}, kb)
    cards = payload.get("cards")
    if not isinstance(cards, list) or not cards:
        return _review_ui_error("load_failed", "卡面加工失败", "load_failed")
    return {"status": "ok", "card": cards[0]}


UIAPI.review_summon_card = _review_ui_summon_card


# ── 复习卡管理页（2026-10-12）：列表 + 增删改/禁用 UI RPC ──────────────────────
# 管理页（替代旧模态）需要「看所有卡 + 增删改」。列表**不做答案隔离**（管理场景、用户是卡的主人）；
# 增删改/禁用复用 agent 工具同一条领域实现（`_review_cards_upsert`/`_review_card_disable`/`_review_card_delete`，
# 均已写前备份+可撤销+审计），UI 侧只做入参校验 + 错误转 `status/code/category`。本块追加在文件末尾 ⇒ 锚点零漂移。

def _clipboard_get_text(self) -> dict:
    """读取系统剪贴板文本（Windows 直读，**不经浏览器 clipboard 权限**）。

    背景（2026-10-24 人反馈）：右键「粘贴」原先走 `navigator.clipboard.readText()`，
    WebView2 下需要 `clipboard-read` 权限（弹「是否允许」⇒ 界面卡住），且要求瞬时用户激活
    （右键菜单的异步回调里手势已过期 ⇒ 静默失败）。改由后端直读系统剪贴板，无权限、无弹窗。

    返回 `read_status` 让调用方能区分「剪贴板为空」与「读取失败」：
    `ok` / `unsupported` / `busy` / `unavailable`（如复制的是图片）/ `error`。
    """
    try:
        from memoria.services import system_clipboard as sc

        text, read_status = sc.read_text_with_status()
        return {
            "status": "ok",
            "text": text,
            "read_status": read_status,
            "source": "system",
        }
    except Exception as e:  # noqa: BLE001
        return {"status": "error", "code": "clipboard_failed", "message": str(e)}


def _clipboard_set_text(self, text: str = "") -> dict:
    """写入系统剪贴板文本（Windows 直写，无权限弹窗）。失败时调用方可回退浏览器 API。"""
    try:
        from memoria.services import system_clipboard as sc

        ok = sc.write_text(text or "")
        return {"status": "ok" if ok else "error", "written": bool(ok)}
    except Exception as e:  # noqa: BLE001
        return {"status": "error", "code": "clipboard_failed", "message": str(e)}


def _review_ui_cards_list(self, kb_path: str | None = None) -> dict:
    """管理页：列出**所有**复习卡（含未到期、含答案、不做隔离）。只读。"""
    from memoria.services.agent.tools.kb import REVIEW_CARDS_REL, _review_load_json

    kb = self._agent_kb(kb_path)
    if kb is None:
        return _review_ui_error("no_kb", "请先打开知识库", "unavailable")
    data, err = _review_load_json(kb, REVIEW_CARDS_REL)
    if err is not None:
        return _review_ui_error("load_failed", f"cards.json 读取失败：{err}", "load_failed")
    if data is None:
        return {"status": "ok", "cards": [], "count": 0, "updated_at": ""}
    if not isinstance(data, dict) or not isinstance(data.get("cards"), list):
        return _review_ui_error("bad_payload", "cards.json 结构非法", "load_failed")
    cards = [c for c in data["cards"] if isinstance(c, dict)]
    return {"status": "ok", "cards": cards, "count": len(cards), "updated_at": data.get("updated_at") or ""}


def _review_ui_cards_upsert(self, cards: Any, kb_path: str | None = None) -> dict:
    """管理页：建/改卡（复用 agent 工具同一条领域实现，写前备份+可撤销+审计）。"""
    from memoria.services.agent.tools.kb import _review_cards_upsert

    kb = self._agent_kb(kb_path)
    if kb is None:
        return _review_ui_error("no_kb", "请先打开知识库", "unavailable")
    if not isinstance(cards, list) or not cards:
        return _review_ui_error("bad_args", "cards 不能为空", "unreviewable")
    out = _review_cards_upsert(kb, REVIEW_UI_SESSION_ID, {"cards": cards})
    if out.error:
        return _review_ui_error(out.code or "upsert_failed", str(out.text), "unreviewable")
    return {"status": "ok", "message": out.text}


def _review_ui_card_delete(self, card_id: str, kb_path: str | None = None) -> dict:
    """管理页：硬删一张卡（复用领域实现；进度 progress.json 保留）。"""
    from memoria.services.agent.tools.kb import _review_card_delete

    kb = self._agent_kb(kb_path)
    if kb is None:
        return _review_ui_error("no_kb", "请先打开知识库", "unavailable")
    cid = str(card_id or "").strip()
    if not cid:
        return _review_ui_error("bad_args", "card_id 不能为空", "unreviewable")
    out = _review_card_delete(kb, REVIEW_UI_SESSION_ID, {"card_id": cid})
    if out.error:
        return _review_ui_error(out.code or "delete_failed", str(out.text), "unreviewable")
    return {"status": "ok", "message": out.text}


def _review_ui_card_disable(self, card_id: str, disabled: bool = True, kb_path: str | None = None) -> dict:
    """管理页：禁用/恢复调度（复用领域实现；只改 disabled 标记、不删定义）。"""
    from memoria.services.agent.tools.kb import _review_card_disable

    kb = self._agent_kb(kb_path)
    if kb is None:
        return _review_ui_error("no_kb", "请先打开知识库", "unavailable")
    cid = str(card_id or "").strip()
    if not cid:
        return _review_ui_error("bad_args", "card_id 不能为空", "unreviewable")
    out = _review_card_disable(kb, REVIEW_UI_SESSION_ID, {"card_id": cid, "disabled": bool(disabled)})
    if out.error:
        return _review_ui_error(out.code or "disable_failed", str(out.text), "unreviewable")
    return {"status": "ok", "message": out.text}


UIAPI.review_cards_list = _review_ui_cards_list
UIAPI.review_cards_upsert = _review_ui_cards_upsert
UIAPI.review_card_delete = _review_ui_card_delete
UIAPI.review_card_disable = _review_ui_card_disable


# ── 聊天拖入文档资源（2026-10-13）：外部文件落临时区 / KB 内文件直接引用 ──────────
# 对齐图片附件 `agent_attach_image` 的同款口径，但落**子目录** `attachments/resources/`、
# 走 `resources.py`（pdf/docx/txt/md → 解析成文本供 `read_resource` 读）。KB 内文件（文件树拖入）
# 传 `rel_path` 直接引用、不复制。本块追加在文件末尾 ⇒ 锚点零漂移。

def agent_attach_resource(self, name: str | None = None, data: str | None = None, rel_path: str | None = None) -> dict:
    """拖入文档资源：外部文件（`data`=纯 base64）落临时区；KB 内文件（`rel_path`）直接引用。"""
    from memoria.services.agent import resources as resources_mod
    from memoria.services.agent.ask_stream import CODE_NO_KB

    kb = self._svc.kb_path
    if not kb:
        return {"status": "error", "code": CODE_NO_KB, "message": "请先打开知识库"}
    if rel_path:
        try:
            return resources_mod.reference_kb_file(kb, str(rel_path))
        except resources_mod.ResourceError as exc:
            return {"status": "error", "code": exc.code, "message": exc.message}
    if not isinstance(name, str) or not isinstance(data, str):
        return {"status": "error", "code": "BAD_FIELD", "message": "name/data 必须是字符串"}
    try:
        raw = resources_mod.decode_base64(data)
        return {"status": "ok", **resources_mod.save_resource(kb, name, raw)}
    except resources_mod.ResourceError as exc:
        return {"status": "error", "code": exc.code, "message": exc.message}
    except OSError as exc:  # 落盘失败（权限/盘满）也要给可展示错误
        return {"status": "error", "code": "BAD_FIELD", "message": f"写入资源目录失败：{exc}"}


UIAPI.agent_attach_resource = agent_attach_resource


# ── 开放题判分回显（2026-10-13）：读单卡最近一条 agent 反馈 ─────────────────────
# 开放题（short/produce）提交后自动触发 agent 判分；卡片轮询本 RPC 拿最新分析回显。
# 复用 `_review_ui_attach_feedback` 同一条读法（只读 attempts.jsonl、取 `kind=="feedback"` 最后一条）。

def review_feedback_latest(self, card_id: str, kb_path: str | None = None) -> dict:
    """读某卡**最近一条 agent 反馈**（开放题判分回显轮询用）。只读；无反馈返回 `feedback: null`。"""
    from memoria.services.agent.tools.kb import _review_load_attempts, _review_record_kind

    kb = self._agent_kb(kb_path)
    if kb is None:
        return _review_ui_error("no_kb", "请先打开知识库", "unavailable")
    cid = str(card_id or "").strip()
    if not cid:
        return _review_ui_error("bad_args", "card_id 不能为空", "unreviewable")
    try:
        rows, _invalid = _review_load_attempts(kb)
    except OSError:
        rows = []
    latest = None
    for row in rows:
        if not isinstance(row, dict) or _review_record_kind(row) != "feedback":
            continue
        if str(row.get("card_id") or "") == cid and str(row.get("source") or "") != "user":
            latest = row
    if latest is None:
        return {"status": "ok", "feedback": None}
    return {"status": "ok", "feedback": {k: latest[k] for k in ("feedback", "verdict", "score", "ts", "attempt_id") if k in latest}}


UIAPI.review_feedback_latest = review_feedback_latest


# ── 开放题多轮（2026-10-13）：记录用户对判分的进一步反馈 ─────────────────────────
# 卡片内多轮对话：用户对 agent 分析再回一句 ⇒ 记成 `kind:"feedback", source:"user"`（复用
# `_review_feedback_commit` 同一条写路径：写前备份、可撤销、审计），随后前端再触发 agent 回应。

def review_feedback_reply(self, card_id: str, reply: str, kb_path: str | None = None) -> dict:
    """记录用户对某卡判分的**进一步反馈**（`kind:"feedback"`, `source:"user"`）。追加式、可撤销、审计。"""
    import datetime as _dt

    from memoria.services.agent.tools.kb import _review_feedback_commit, _review_now_utc

    kb = self._agent_kb(kb_path)
    if kb is None:
        return _review_ui_error("no_kb", "请先打开知识库", "unavailable")
    cid = str(card_id or "").strip()
    text = str(reply or "").strip()
    if not cid:
        return _review_ui_error("bad_args", "card_id 不能为空", "unreviewable")
    if not text:
        return _review_ui_error("bad_args", "反馈内容不能为空", "unreviewable")
    record = {
        "kind": "feedback",
        "ts": _review_now_utc(),
        "date": _dt.date.today().isoformat(),
        "card_id": cid,
        "feedback": text,
        "source": "user",
    }
    ok, payload = _review_feedback_commit(kb, REVIEW_UI_SESSION_ID, record, rating=None)
    if not ok:
        return _review_ui_error(payload.get("code") or "write_failed", payload.get("message") or "写入失败", "unreviewable")
    return {"status": "ok", "message": "已记录反馈"}


UIAPI.review_feedback_reply = review_feedback_reply

# 系统剪贴板（2026-10-24）：绕开 WebView2 clipboard 权限弹窗与瞬时用户激活限制
UIAPI.clipboard_get_text = _clipboard_get_text
UIAPI.clipboard_set_text = _clipboard_set_text


# ── 2026-10-25 追加（0.4.7-task-91）：`agent_session_load` 的**字符预算占用**派生 ──────────
# 落点纪律：整段追加在**文件末尾**（所有 `ui.py:<行号>` 锚点之后）⇒ 既有文档锚点零漂移。
#
# 口径（唯一事实源在服务层，不在这里算）：`history.session_context_usage()` =
# `history_chars(build_history(kb, sid))` / `MAX_HISTORY_CHARS(32_000 字符)`；阈值 =
# `compaction.compact_threshold_chars()`（= ×0.8 = 25_600）。**分子分母都是字符**，
# 与 token 用量（`loop/end.usage` → 面板 `agent.statusBar.*`）是**两条独立口径**，绝不混算。
#
# 为什么放在这里（而不是写进方法体）：方法体在 `agent_session_load()` docstring 之后，
# 往里加行会把 `agent_usage_stats` / `agent_session_delete` / `agent_session_rename` 等
# **下方符号**整体推位，打破 `tests/test_doc_anchors.py` 的 `<文件>:<行号>` 锚点校验
# （本任务首版就因此红过 3 条）。故：方法体改动压到 0 行净增，派生逻辑挪到文件末尾。
def _agent_context_usage(kb: str, session_id: str) -> dict | None:
    """字符预算占用（只读）；读盘/形状异常 ⇒ `None`（前端按"未知"降级，绝不因此让载入失败）。"""
    try:
        from memoria.services.agent.session import session_context_usage

        return session_context_usage(kb, session_id)
    except (OSError, ValueError):
        return None


# ── 2026-10-26 追加（0.4.10 task-178）：KGViz 埋点 E1/E2 的两条 RPC ───────────────
# 落点纪律：整段追加在文件末尾（所有既有 `ui.py:<行号>` 锚点之后）⇒ 文档锚点零漂移。
# 设计：`docs/design/kg-visualization-v0.md §5`（D-KGV-08）；只记拓扑/事件事实，不记映射产出。
# 安全：存储走 task-160 的用户态目录（`%LOCALAPPDATA%\Memoria\config\graph-telemetry.jsonl`），
#       本地 append-only、不联网；写失败一律静默降级（T-tel-7），不打断用户操作。
def _graph_telemetry_record(self, events=None, context=None) -> dict:
    """录入 1..N 条 E1/E2 事件（append-only）。永不抛错：异常 ⇒ status=degraded。"""
    try:
        from memoria.storage.graph_telemetry import record_events

        return record_events(events, context)
    except Exception as exc:  # noqa: BLE001 - 埋点失败不得影响主功能
        return {
            "status": "degraded",
            "appended": 0,
            "write_failures": 1,
            "error": f"{type(exc).__name__}: {exc}"[:300],
        }


UIAPI.record_graph_telemetry = _graph_telemetry_record


def _graph_telemetry_summary(self) -> dict:
    """只读汇总：nodeRadius 改过几次/从多少到多少 + graphStyle 启用分布。"""
    try:
        from memoria.storage.graph_telemetry import summary

        return summary()
    except Exception as exc:  # noqa: BLE001
        return {
            "status": "degraded",
            "events_total": 0,
            "error": f"{type(exc).__name__}: {exc}"[:300],
        }


UIAPI.get_graph_telemetry_summary = _graph_telemetry_summary


# ══════════════════════════════════════════════════════════════════════════
# 0.5 多层次图谱：**只读** RPC `get_multilevel_graph_vm`（B4.1 · task-358）
#
# 为什么在 ui.py 里组合管线：Lead 裁 A 方案——只加只读 RPC，不扩大 UI 写域。
# 本段**只调用** B1–B3 既有实现（DataSourceReader→GraphViewBuilder→
# ClusterRunBuilder→AdmissionService→ViewModelBuilder），**不重写**取景/裁剪/
# presence/预算；presence 的唯一裁剪者仍是 AdmissionService（S4-1）。
#
# 契约要点：
# - `vm` 严格 S3 白名单（S3-12 + ADDENDUM-1/2，由 view_model.validate_vm 校验）；
# - `presentation.degrees/files` 来自**同一只读 DataSource**，**不塞进 VM**（S3-12）；
# - 只读：不写 sidecar / 不写 cache；DataSourceReader 自带 D-3 写守卫；
# - 失败一律结构化 `GRAPH_*` 错误（S6-9），UI 可据此回退 legacy 渲染；
# - budget 缺省 = S8 冻结值 200 nodes / 400 edges / 180ms，**超限即结构化失败**。
# ══════════════════════════════════════════════════════════════════════════

#: 叶层（单 KP 粒度，S0-2：L_L）。默认取景层级。
MULTILEVEL_LEVEL_LEAF = "LL"
#: 顶层（全库簇，S0-2：L0）。只有存在多成员簇时可用。
MULTILEVEL_LEVEL_TOP = "L0"
#: budget 冻结上限（S8）：**请求超过即结构化失败**，不静默截断。
MULTILEVEL_BUDGET_CAPS = {"max_nodes": 200, "max_edges": 400, "animation_ms": 180}
#: 缺省 view_family / dimension（A=关联扩展维，S1-5）。
MULTILEVEL_DEFAULT_FAMILY = "default"
MULTILEVEL_DEFAULT_DIMENSION = "A"
#: 允许的维度（S4-7：未知/保留维度 fail-closed）。
MULTILEVEL_DIMENSIONS = ("A", "H")
#: RPC 接受的参数名（多余键一律拒绝，避免静默忽略调用方意图）。
MULTILEVEL_PARAM_KEYS = (
    "level", "view_family", "dimension_id", "focus", "hop", "new_hop", "mode", "budget",
)


def _mlvm_canonical_bytes(payload) -> bytes:
    import json as _json

    text = _json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return (text + "\n").encode("utf-8")


def _mlvm_sha256(payload) -> str:
    import hashlib as _hashlib

    return _hashlib.sha256(_mlvm_canonical_bytes(payload)).hexdigest()


def _mlvm_error_payload(exc) -> dict:
    """把异常转成结构化 `GRAPH_*` 错误（S6-9）；保留 `message` 便于旧 UI 提示。"""
    from memoria.graph.multilevel.errors import GRAPH_INTERNAL, GraphError

    if isinstance(exc, GraphError):
        envelope = exc.to_envelope()
    else:
        envelope = GraphError(
            GRAPH_INTERNAL, f"{type(exc).__name__}: {exc}"[:300]
        ).to_envelope()
    return {
        "status": "error",
        "error": envelope,
        "message": envelope.get("message", "")[:300],
    }


def _mlvm_normalize_params(raw, overrides) -> dict:
    """合并 `params` 字典与关键字参数；未知键/非法类型 ⇒ `GRAPH_TOOL_INPUT_INVALID`。"""
    from memoria.graph.multilevel.errors import GRAPH_TOOL_INPUT_INVALID, GraphError

    merged: dict = {}
    if raw is not None:
        if not isinstance(raw, dict):
            raise GraphError(
                GRAPH_TOOL_INPUT_INVALID,
                "params 必须是对象（dict）",
                detail={"kind": "params", "got": type(raw).__name__},
            )
        merged.update(raw)
    merged.update(overrides or {})
    unknown = sorted(set(merged) - set(MULTILEVEL_PARAM_KEYS))
    if unknown:
        raise GraphError(
            GRAPH_TOOL_INPUT_INVALID,
            f"未知参数：{unknown}",
            detail={"unknown": unknown, "allowed": list(MULTILEVEL_PARAM_KEYS)},
        )
    return merged


def _mlvm_budget(raw) -> dict:
    """校验 budget；**缺省 = S8 冻结值**，超上限/非正整数 ⇒ `GRAPH_BUDGET_INVALID`。"""
    from memoria.graph.multilevel.errors import GRAPH_BUDGET_INVALID, GraphError

    budget = dict(MULTILEVEL_BUDGET_CAPS)          # 缺省即冻结值
    if raw is None:
        return budget
    if not isinstance(raw, dict):
        raise GraphError(GRAPH_BUDGET_INVALID, "budget 必须是对象",
                         detail={"got": type(raw).__name__})
    unknown = sorted(set(raw) - set(MULTILEVEL_BUDGET_CAPS))
    if unknown:
        raise GraphError(GRAPH_BUDGET_INVALID, f"budget 含未知键：{unknown}",
                         detail={"unknown": unknown})
    for key, value in raw.items():
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            raise GraphError(GRAPH_BUDGET_INVALID, f"budget.{key} 必须是 ≥1 整数",
                             detail={"key": key, "value": repr(value)})
        if value > MULTILEVEL_BUDGET_CAPS[key]:
            raise GraphError(
                GRAPH_BUDGET_INVALID,
                f"budget.{key}={value} 超过 S8 冻结上限 {MULTILEVEL_BUDGET_CAPS[key]}",
                detail={"key": key, "value": value, "cap": MULTILEVEL_BUDGET_CAPS[key]},
            )
        budget[key] = value
    return budget


def _mlvm_manifest_sha(kb_path: str) -> str:
    """`.memoria/manifest.yaml` 的 sha（只读；缺失返回空串）。"""
    import hashlib as _hashlib
    import os as _os

    path = _os.path.join(kb_path, ".memoria", "manifest.yaml")
    if not _os.path.isfile(path):
        return ""
    with open(path, "rb") as fh:
        return _hashlib.sha256(fh.read()).hexdigest()


def _mlvm_edition_sha(kb_path: str, datasource) -> str:
    """语料版本身份：`sha256(canonical({kind, data_source, manifest_sha}))`。

    S6-6/S5 要求 `edition_sha` 由本地派生且可复算。B1 的 `DataSource.canonical_id`
    已覆盖"内容（kps+edges）+ manifest sha"；此处再显式拼上 manifest sha 并打版本标识，
    使计算式**对调用方公开可复算**（测试按同一式子重算）。
    （S5/G6 的全局 edition 派生归 B5；本 RPC 只保证本地可复算、随内容变化。）
    """
    return _mlvm_sha256({
        "kind": "memoria.graph.edition/v1",
        "data_source": str(getattr(datasource, "canonical_id", "") or ""),
        "manifest_sha": _mlvm_manifest_sha(kb_path),
    })


def _mlvm_default_focus(datasource, kp_ids: tuple[str, ...]) -> str:
    """默认 focus = 全库无向 degree 最高的 KP（tie-break canonical id）。

    P0 task-380：旧默认取最小 id，遇到孤立 KP 会只显示 1 个节点。这里只改
    **默认选择**，不改变 S4 `F={focus}` 语义；显式 focus 仍优先。
    """
    degree = {str(kid): 0 for kid in kp_ids}
    for edge in (getattr(datasource, "edges", ()) or ()):
        src = str(edge.get("source_id") or "")
        if src in degree:
            degree[src] += 1
        for tgt in edge.get("targets") or ():
            tgt = str(tgt)
            if tgt in degree:
                degree[tgt] += 1
    if not degree:
        return kp_ids[0] if kp_ids else ""
    return sorted(degree.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]


def _mlvm_groups(vm, files: dict[str, str], kb_path: str = "") -> list[dict]:
    """**Presentation-only** 文件/section 分组（task-380 裁决 ②）。

    - 只对 VM 内 `presence=shown` 的 KP 分组（不伪造 cluster kind、不进 VM、不写 sidecar）；
    - `file`/`section` 来自 DataSource 的 KP.file（只读）；
    - `presentation_only=true`：UI 可折叠展示，但**不是 S2 cluster**；
    - `.memoria/demo-groups.json`（仅 dev demo）可覆盖为显式容器组，如 L0_1。
    """
    import json as _json
    import os as _os

    shown_ids = []
    for node in (vm.get("nodes") or ()):
        if node.get("kind") != "kp":
            continue
        if (node.get("presence") or "shown") != "shown":
            continue
        shown_ids.append(str(node["id"]))
    if kb_path:
        demo_path = _os.path.join(kb_path, ".memoria", "demo-groups.json")
        if _os.path.isfile(demo_path):
            try:
                raw = _json.loads(open(demo_path, encoding="utf-8").read())
            except Exception:
                raw = {}
            groups = []
            for item in (raw.get("groups") or []):
                # 2026-11-15：demo 容器成员不要按根站 shown 过滤；否则进入组后
                # 被根站预算 suppressed 的新建成员会整体消失。
                members = [str(x) for x in (item.get("member_ids") or []) if str(x).strip()]

                def _num_or_none(key):
                    val = item.get(key)
                    return float(val) if isinstance(val, (int, float)) and not isinstance(val, bool) else None

                groups.append({
                    "group_id": str(item.get("group_id") or ""),
                    # task-391 rev47：子簇（如 L0_1_C1）用 parent_id 表达层级；父站不显示子簇
                    "parent_id": str(item.get("parent_id") or ""),
                    "file": str(item.get("file") or ""),
                    "section": str(item.get("section") or item.get("label") or item.get("group_id") or ""),
                    # task-391 rev26：demo 容器标签只显示 L0_x（不追加成员数后缀），由 adapter 优先消费。
                    "label": str(item.get("label") or item.get("section") or item.get("group_id") or ""),
                    "member_ids": members,
                    "count": len(members),
                    "presentation_only": True,
                    "container": True,
                    "empty_container": bool(item.get("empty_container")),
                    # 空容器/固定排布：presentation 初值（渲染后可被力移动）
                    "x": _num_or_none("x"),
                    "y": _num_or_none("y"),
                })
            groups = [g for g in groups if g["group_id"]]
            if groups:
                return groups
    by_file: dict[str, list[str]] = {}
    for kid in sorted(shown_ids):
        file_rel = str(files.get(kid) or "")
        if not file_rel:
            continue
        by_file.setdefault(file_rel, []).append(kid)
    groups = []
    for file_rel in sorted(by_file):
        members = sorted(set(by_file[file_rel]))
        section = _os.path.splitext(_os.path.basename(file_rel))[0]
        groups.append({
            "group_id": f"file:{file_rel}",
            "file": file_rel,
            "section": section,
            "member_ids": members,
            "count": len(members),
            "presentation_only": True,
        })
    return groups


def _mlvm_demo_subgraph_nodes(kb_path: str = "") -> list[str]:
    """task-391 rev50：**presentation-only** 节点子图谱入口（demo）。

    只来自 `.memoria/demo-groups.json` 的顶层 `subgraph_nodes[]`；纯展示标记，不进 VM/数据边。
    """
    import json as _json
    import os as _os

    if not kb_path:
        return []
    demo_path = _os.path.join(kb_path, ".memoria", "demo-groups.json")
    if not _os.path.isfile(demo_path):
        return []
    try:
        raw = _json.loads(open(demo_path, encoding="utf-8").read())
    except Exception:
        return []
    out: list[str] = []
    for item in (raw.get("subgraph_nodes") or []):
        kp_id = str(item or "").strip()
        if kp_id and kp_id not in out:
            out.append(kp_id)
    return out


def _mlvm_demo_links(kb_path: str = "") -> list[dict]:
    """task-391 rev26：**presentation-only** demo 连线（容器↔容器 / 容器↔KP）。

    - 只来自 `.memoria/demo-groups.json` 的 `links[]`（dev demo）；
    - 纯展示连接：**不进 VM、不入数据边、不进 `_edgeList`/edge 统计**，由 Renderer 单独绘制；
    - 端点身份：组用 `group:<group_id>`，KP 用裸 id。
    """
    import json as _json
    import os as _os

    if not kb_path:
        return []
    demo_path = _os.path.join(kb_path, ".memoria", "demo-groups.json")
    if not _os.path.isfile(demo_path):
        return []
    try:
        raw = _json.loads(open(demo_path, encoding="utf-8").read())
    except Exception:
        return []
    out: list[dict] = []
    for item in (raw.get("links") or []):
        if not isinstance(item, dict):
            continue
        src = str(item.get("source") or item.get("from") or "")
        tgt = str(item.get("target") or item.get("to") or "")
        if not src or not tgt:
            continue
        out.append({
            "source": src,
            "target": tgt,
            "kind": str(item.get("kind") or "structure"),
            "presentation_only": True,
        })
    return out


def _mlvm_presentation(datasource, vm, kb_path: str = "") -> dict:
    """从**同一只读 DataSource** 算 `degrees`/`files`；只返回 VM 内 KP 节点的子集。

    S3-12：这些是 Presentation 侧信息，**不得进 VM**（VM 只放渲染所需白名单字段）。
    degree = 该 KP 在 DataSource 边集中出现的次数（作为 source 或 target 各计 1）。
    task-380：额外返回 Presentation-only `groups`（按文件/section 的 shown KP 分组）。
    task-381：额外返回只读 `names`（kp_id → KP.name，fallback id），供 Renderer 标签。
    """
    vm_node_ids = {str(n["id"]) for n in (vm.get("nodes") or [])}
    degrees: dict[str, int] = {}
    files: dict[str, str] = {}
    names: dict[str, str] = {}

    for kp in (getattr(datasource, "kps", ()) or ()):
        kp_id = str(kp.get("id") or "")
        if not kp_id or kp_id not in vm_node_ids:
            continue
        degrees[kp_id] = 0
        names[kp_id] = str(kp.get("name") or kp.get("label") or kp_id)
        file_rel = kp.get("file")
        if file_rel:
            files[kp_id] = str(file_rel)

    for edge in (getattr(datasource, "edges", ()) or ()):
        src = str(edge.get("source_id") or "")
        if src in degrees:
            degrees[src] += 1
        for tgt in edge.get("targets") or ():
            tgt = str(tgt)
            if tgt in degrees:
                degrees[tgt] += 1

    return {
        "degrees": dict(sorted(degrees.items())),
        "files": dict(sorted(files.items())),
        "names": dict(sorted(names.items())),
        "groups": _mlvm_groups(vm, files, kb_path),
        # task-391 rev26：presentation-only demo 连线（容器链 / 容器→KP），不参与数据边。
        "links": _mlvm_demo_links(kb_path),
        # task-391 rev50：presentation-only 节点子图谱入口标记（demo 只对 node-010 启用）
        "subgraph_nodes": _mlvm_demo_subgraph_nodes(kb_path),
    }


def _mlvm_view_family(level: str, family_id: str, dimension_id: str):
    """构造 `ViewFamily`（R-2 冻结四元组）。

    `level_chain` 的构造决定该层是叶层还是簇层：
    - `level == "LL"` ⇒ 叶层（单 KP 粒度），chain 只含叶层；
    - 其它 level ⇒ 非叶层，chain = `(level, "LL")`（真实嵌套簇 chain 归 B4.2/B5）。
    """
    from memoria.graph.multilevel.graph_view import ViewFamily

    if level == MULTILEVEL_LEVEL_LEAF:
        chain = (MULTILEVEL_LEVEL_LEAF,)
        basis = "relation_neighborhood"
    else:
        chain = (level, MULTILEVEL_LEVEL_LEAF)
        basis = "level_partition"
    return ViewFamily(family_id=family_id, basis=basis,
                      dimension_id=dimension_id, level_chain=chain)


def _mlvm_build(kb_path: str, params: dict) -> dict:
    """只读管线：DataSource → GraphView → ClusterRun → Admission → VM。"""
    from memoria.graph.multilevel.admission import AdmissionService, make_frame_spec
    from memoria.graph.multilevel.cluster_run import ClusterRunBuilder
    from memoria.graph.multilevel.datasource import DataSourceReader
    from memoria.graph.multilevel.errors import (
        GRAPH_INTERNAL,
        GRAPH_TOOL_INPUT_INVALID,
        GraphError,
    )
    from memoria.graph.multilevel.graph_view import GraphViewBuilder
    from memoria.graph.multilevel.view_model import ViewModelBuilder, validate_vm

    budget = _mlvm_budget(params.get("budget"))
    level = str(params.get("level") or MULTILEVEL_LEVEL_LEAF)
    family_id = str(params.get("view_family") or MULTILEVEL_DEFAULT_FAMILY)
    dimension_id = str(params.get("dimension_id") or MULTILEVEL_DEFAULT_DIMENSION)
    hop_raw = params.get("hop", 1)
    new_hop = params.get("new_hop", False)
    mode = str(params.get("mode") or "default")

    if dimension_id not in MULTILEVEL_DIMENSIONS:
        raise GraphError(
            GRAPH_TOOL_INPUT_INVALID,
            f"dimension_id 必须是 {MULTILEVEL_DIMENSIONS} 之一（S4-7：保留/未知维度 fail-closed）",
            detail={"dimension_id": dimension_id},
        )
    if not isinstance(hop_raw, int) or isinstance(hop_raw, bool) or hop_raw < 1 or hop_raw > 2:
        raise GraphError(GRAPH_TOOL_INPUT_INVALID, "hop 必须是 1 或 2（S1-5）",
                         detail={"hop": repr(hop_raw)})
    if not isinstance(new_hop, bool):
        raise GraphError(GRAPH_TOOL_INPUT_INVALID, "new_hop 必须是 bool",
                         detail={"new_hop": repr(new_hop)})

    # ① 事实（只读；DataSourceReader 内含 D-3 写守卫 + 契约 sha 绑定）
    datasource = DataSourceReader(kb_path).read()
    kp_ids = tuple(sorted(str(k["id"]) for k in datasource.kps if k.get("id")))
    if not kp_ids:
        raise GraphError(GRAPH_INTERNAL, "知识库没有知识点，无法取景",
                         detail={"kb_path": kb_path, "kp_count": 0})

    # ② 焦点：显式 focus 优先；缺省 = 全库 degree 最高 hub（task-380 P0）
    focus = str(params.get("focus") or "")
    if not focus:
        focus = _mlvm_default_focus(datasource, kp_ids)

    # ③ 簇 run（B2；真实语料 E_sem=0 ⇒ no_semantic_edges 是合法状态）
    run = ClusterRunBuilder().build(datasource, level_id=level, view_family_id=family_id)

    # ④ 视图（B2）：叶层直接全 KP；非叶层必须有**多成员簇**，否则不伪造簇（S2-12）
    view_family = _mlvm_view_family(level, family_id, dimension_id)
    if level == MULTILEVEL_LEVEL_LEAF:
        graph_view = GraphViewBuilder().build(
            datasource, level=level, view_family=view_family, has_semantic=run.status == "ok",
        )
    else:
        multi = [c for c in run.clusters if c.get("size", 0) >= 2]
        if not multi:
            raise GraphError(
                GRAPH_INTERNAL,
                f"level={level} 需要多成员簇，但当前语料无簇（S2-12：不得用结构边伪造簇）",
                detail={
                    "level": level,
                    "run_status": run.status,
                    "suggested_level": MULTILEVEL_LEVEL_LEAF,
                },
            )
        graph_view = GraphViewBuilder().build(
            datasource, level=level, view_family=view_family, cluster_run=run,
            has_semantic=True,
        )

    # ⑤ 取景（B3，presence 的唯一裁剪者）——不重写任何裁剪逻辑
    frame_spec = make_frame_spec(
        level=level, view_family=family_id, dimension_id=dimension_id,
        focus=focus, hop=hop_raw, new_hop=new_hop, mode=mode,
        max_nodes=budget["max_nodes"], max_edges=budget["max_edges"],
    )
    admission = AdmissionService().admit(
        frame_spec=frame_spec, graph_view=graph_view, datasource=datasource, run=run,
    )

    # ⑥ VM（B3；严格 S3 白名单，含 ADDENDUM-1/2）
    vm = ViewModelBuilder().build(admission, level_label=level)
    problems = validate_vm(vm)
    if problems:
        raise GraphError(GRAPH_INTERNAL, "VM 不合 S3 白名单（fail-closed）",
                         detail={"problems": problems[:10]})

    return {
        "status": "ok",
        "vm": vm,
        "presentation": _mlvm_presentation(datasource, vm, kb_path),
        "edition_sha": _mlvm_edition_sha(kb_path, datasource),
        "frame_id": frame_spec.canonical_sha(),     # = sha256(canonical(S4_FRAME_SPEC))
        "rule_histogram": dict(admission.rule_histogram),
        "suppressed_summary": admission.suppressed_summary(),
    }


def _get_multilevel_graph_vm(self, params: dict | None = None, **overrides) -> dict:
    """**只读** RPC：多层次图谱 VM + Presentation 辅助信息（B4.1 · task-358）。

    调用方式（三种都支持）::

        api.get_multilevel_graph_vm({"level": "LL", "focus": "kp-1"})
        api.get_multilevel_graph_vm(level="LL", focus="kp-1")
        api.get_multilevel_graph_vm()          # 全用缺省

    返回::

        {status:"ok", vm, presentation:{degrees, files},
         edition_sha, frame_id, rule_histogram, suppressed_summary}

    失败::

        {status:"error", error:{code:"GRAPH_*", legacy_code, severity, i18n_key,
                                message, audit_id, detail}, message}

    只读：不写 sidecar / 不写 cache；每次调用现算，不落盘。
    """
    try:
        if not self.kb_path:
            from memoria.graph.multilevel.errors import GRAPH_INTERNAL, GraphError

            raise GraphError(GRAPH_INTERNAL, "未打开知识库",
                             detail={"hint": "先 set_kb_path / open 一个知识库"})
        merged = _mlvm_normalize_params(params, overrides)
        return _mlvm_build(self.kb_path, merged)
    except Exception as exc:  # noqa: BLE001 — RPC 边界：任何异常都必须变成结构化错误
        return _mlvm_error_payload(exc)


UIAPI.get_multilevel_graph_vm = _get_multilevel_graph_vm




# ── 2026-11-10：会话上下文结构化拆分（DSH ContextMeter breakdown 的只读 RPC）─────────
# 落点纪律：整段追加在文件末尾（所有既有 `ui.py:<行号>` 锚点之后）⇒ 文档锚点零漂移。
# 口径：字符是真实预算（`history.MAX_HISTORY_CHARS`），token 是 `chars/4` 估算，
# 响应里显式带 `estimate.tokens_are_estimated=true`，前端绝不把估算值冒充当计费值。
def _agent_context_breakdown(
    self,
    kb_path: str | None = None,
    session_id: str | None = None,
    model: str | None = None,
) -> dict:
    """只读 RPC：返回 system / tools / messages 三段字符与估算 token。

    参数：`kb_path` 省略 ⇒ 当前库；`session_id` 为空 ⇒ `{status:"error",code:"no_session"}`；
    `model` 省略 ⇒ 由前端传入当前配置模型（仅用于 system prompt 中模型相关文案）。
    失败不抛裸异常：`{status:"error", code, message}`。
    """
    kb = self._agent_kb(kb_path)
    if kb is None:
        return {"status": "error", "code": "no_kb", "message": "请先打开知识库"}
    sid = str(session_id or "").strip()
    if not sid:
        return {"status": "error", "code": "no_session", "message": "当前没有可分析的会话"}
    try:
        from memoria.services.agent.context_breakdown import build_context_breakdown

        return build_context_breakdown(kb, sid, model or "")
    except Exception as exc:  # noqa: BLE001 — RPC 边界：任何异常都转结构化错误
        return {"status": "error", "code": "context_breakdown_failed", "message": str(exc)}


UIAPI.agent_context_breakdown = _agent_context_breakdown
