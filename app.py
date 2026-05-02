import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from typing import Optional

from manager import TaskManager
from models import Task


class TodoApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("个人日程待办管理器")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)

        self.manager = TaskManager()
        self.selected_task_id: Optional[int] = None
        self.editing_task: Optional[Task] = None

        self.priority_colors = {
            "high": "#dc3545",
            "medium": "#fd7e14",
            "low": "#28a745"
        }
        self.priority_names = {
            "high": "高",
            "medium": "中",
            "low": "低"
        }
        self.category_names = ["学习", "工作", "生活"]

        self.setup_styles()
        self.create_ui()
        self.refresh_lists()

    def setup_styles(self):
        style = ttk.Style()
        style.configure("Treeview", rowheight=30, font=("微软雅黑", 10))
        style.configure("Treeview.Heading", font=("微软雅黑", 11, "bold"))
        style.configure("TButton", font=("微软雅黑", 10), padding=5)
        style.configure("TLabel", font=("微软雅黑", 10))
        style.configure("TEntry", font=("微软雅黑", 10))
        style.configure("TCombobox", font=("微软雅黑", 10))

    def create_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill=tk.X, pady=(0, 10))

        title_label = ttk.Label(top_frame, text="📅 个人日程待办管理器", font=("微软雅黑", 18, "bold"))
        title_label.pack()

        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(0, 10))

        self.add_btn = ttk.Button(control_frame, text="➕ 添加任务", command=self.open_add_dialog)
        self.add_btn.pack(side=tk.LEFT, padx=5)

        self.edit_btn = ttk.Button(control_frame, text="✏️ 编辑任务", command=self.edit_selected_task)
        self.edit_btn.pack(side=tk.LEFT, padx=5)

        self.delete_btn = ttk.Button(control_frame, text="🗑️ 删除任务", command=self.delete_selected_task)
        self.delete_btn.pack(side=tk.LEFT, padx=5)

        self.toggle_btn = ttk.Button(control_frame, text="✅ 标记完成/待办", command=self.toggle_selected_task)
        self.toggle_btn.pack(side=tk.LEFT, padx=5)

        filter_frame = ttk.Frame(main_frame)
        filter_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(filter_frame, text="分类筛选:").pack(side=tk.LEFT, padx=5)
        self.category_filter = ttk.Combobox(filter_frame, values=["全部"] + self.category_names, width=10)
        self.category_filter.set("全部")
        self.category_filter.pack(side=tk.LEFT, padx=5)
        self.category_filter.bind("<<ComboboxSelected>>", lambda e: self.refresh_lists())

        ttk.Label(filter_frame, text="优先级筛选:").pack(side=tk.LEFT, padx=5)
        self.priority_filter = ttk.Combobox(filter_frame, values=["全部", "高", "中", "低"], width=10)
        self.priority_filter.set("全部")
        self.priority_filter.pack(side=tk.LEFT, padx=5)
        self.priority_filter.bind("<<ComboboxSelected>>", lambda e: self.refresh_lists())

        lists_frame = ttk.Frame(main_frame)
        lists_frame.pack(fill=tk.BOTH, expand=True)

        pending_frame = ttk.LabelFrame(lists_frame, text="📋 待办任务", padding="5")
        pending_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        pending_columns = ("category", "title", "due_date", "priority", "created_at")
        self.pending_tree = ttk.Treeview(pending_frame, columns=pending_columns, show="headings", height=12)
        
        self.pending_tree.heading("category", text="分类")
        self.pending_tree.heading("title", text="任务标题")
        self.pending_tree.heading("due_date", text="截止时间")
        self.pending_tree.heading("priority", text="优先级")
        self.pending_tree.heading("created_at", text="创建时间")

        self.pending_tree.column("category", width=60, anchor=tk.CENTER)
        self.pending_tree.column("title", width=200, anchor=tk.W)
        self.pending_tree.column("due_date", width=100, anchor=tk.CENTER)
        self.pending_tree.column("priority", width=60, anchor=tk.CENTER)
        self.pending_tree.column("created_at", width=140, anchor=tk.CENTER)

        pending_scroll = ttk.Scrollbar(pending_frame, orient=tk.VERTICAL, command=self.pending_tree.yview)
        self.pending_tree.configure(yscrollcommand=pending_scroll.set)
        self.pending_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        pending_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.pending_tree.bind("<<TreeviewSelect>>", self.on_pending_select)
        self.pending_tree.bind("<Double-1>", lambda e: self.edit_selected_task())

        self.pending_tree.tag_configure("overdue", foreground="#dc3545")
        self.pending_tree.tag_configure("priority_high", foreground="#dc3545")
        self.pending_tree.tag_configure("priority_medium", foreground="#fd7e14")
        self.pending_tree.tag_configure("priority_low", foreground="#28a745")

        completed_frame = ttk.LabelFrame(lists_frame, text="✅ 已完成任务", padding="5")
        completed_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))

        completed_columns = ("category", "title", "due_date", "priority", "created_at")
        self.completed_tree = ttk.Treeview(completed_frame, columns=completed_columns, show="headings", height=12)
        
        self.completed_tree.heading("category", text="分类")
        self.completed_tree.heading("title", text="任务标题")
        self.completed_tree.heading("due_date", text="截止时间")
        self.completed_tree.heading("priority", text="优先级")
        self.completed_tree.heading("created_at", text="完成时间")

        self.completed_tree.column("category", width=60, anchor=tk.CENTER)
        self.completed_tree.column("title", width=200, anchor=tk.W)
        self.completed_tree.column("due_date", width=100, anchor=tk.CENTER)
        self.completed_tree.column("priority", width=60, anchor=tk.CENTER)
        self.completed_tree.column("created_at", width=140, anchor=tk.CENTER)

        completed_scroll = ttk.Scrollbar(completed_frame, orient=tk.VERTICAL, command=self.completed_tree.yview)
        self.completed_tree.configure(yscrollcommand=completed_scroll.set)
        self.completed_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        completed_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.completed_tree.bind("<<TreeviewSelect>>", self.on_completed_select)
        self.completed_tree.bind("<Double-1>", lambda e: self.edit_selected_task())

        self.completed_tree.tag_configure("completed", foreground="#6c757d")

        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, pady=(10, 0))

        self.status_label = ttk.Label(status_frame, text="就绪")
        self.status_label.pack(side=tk.LEFT)

        self.count_label = ttk.Label(status_frame, text="待办: 0 | 已完成: 0")
        self.count_label.pack(side=tk.RIGHT)

    def refresh_lists(self):
        for item in self.pending_tree.get_children():
            self.pending_tree.delete(item)
        for item in self.completed_tree.get_children():
            self.completed_tree.delete(item)

        category_filter = self.category_filter.get()
        priority_filter = self.priority_filter.get()

        pending_tasks = self.manager.get_pending_tasks()
        filtered_pending = self.manager.filter_tasks(
            pending_tasks, category_filter, priority_filter
        )

        for task in filtered_pending:
            tags = []
            if task.is_overdue():
                tags.append("overdue")
            else:
                tags.append(f"priority_{task.priority}")

            self.pending_tree.insert("", tk.END, iid=str(task.id), values=(
                task.category,
                task.title,
                task.due_date if task.due_date else "无",
                self.priority_names[task.priority],
                task.created_at
            ), tags=tags)

        completed_tasks = self.manager.get_completed_tasks()
        filtered_completed = self.manager.filter_tasks(
            completed_tasks, category_filter, priority_filter
        )

        for task in filtered_completed:
            time_display = task.completed_at if task.completed_at else "未记录"
            self.completed_tree.insert("", tk.END, iid=str(task.id), values=(
                task.category,
                task.title,
                task.due_date if task.due_date else "无",
                self.priority_names[task.priority],
                time_display
            ), tags=("completed",))

        pending_count = len(filtered_pending)
        completed_count = len(filtered_completed)
        self.count_label.config(text=f"待办: {pending_count} | 已完成: {completed_count}")

        overdue_count = sum(1 for t in filtered_pending if t.is_overdue())
        if overdue_count > 0:
            self.status_label.config(text=f"⚠️ 有 {overdue_count} 个任务已超时！", foreground="#dc3545")
        else:
            self.status_label.config(text="就绪", foreground="black")
        
        self.selected_task_id = None
        self.update_button_states(False)

    def update_button_states(self, has_selection: bool):
        state = tk.NORMAL if has_selection else tk.DISABLED
        self.edit_btn.configure(state=state)
        self.delete_btn.configure(state=state)
        self.toggle_btn.configure(state=state)

    def on_pending_select(self, event):
        selection = self.pending_tree.selection()
        if selection:
            self.selected_task_id = int(selection[0])
            self.completed_tree.selection_remove(self.completed_tree.selection())
            self.update_button_states(True)
        else:
            self.selected_task_id = None
            self.update_button_states(False)

    def on_completed_select(self, event):
        selection = self.completed_tree.selection()
        if selection:
            self.selected_task_id = int(selection[0])
            self.pending_tree.selection_remove(self.pending_tree.selection())
            self.update_button_states(True)
        else:
            self.selected_task_id = None
            self.update_button_states(False)

    def get_selected_task(self) -> Optional[Task]:
        if not self.selected_task_id:
            return None
        return self.manager.get_task_by_id(self.selected_task_id)

    def open_add_dialog(self):
        self.editing_task = None
        self.open_task_dialog("添加新任务")

    def edit_selected_task(self):
        task = self.get_selected_task()
        if not task:
            messagebox.showwarning("提示", "请先选择一个任务")
            return
        self.editing_task = task
        self.open_task_dialog("编辑任务")

    def open_task_dialog(self, title: str):
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("400x350")
        dialog.transient(self.root)
        dialog.grab_set()

        dialog_frame = ttk.Frame(dialog, padding="20")
        dialog_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(dialog_frame, text="任务标题:").grid(row=0, column=0, sticky=tk.W, pady=5)
        title_entry = ttk.Entry(dialog_frame, width=35)
        title_entry.grid(row=0, column=1, pady=5, padx=10)

        ttk.Label(dialog_frame, text="任务描述:").grid(row=1, column=0, sticky=tk.NW, pady=5)
        desc_text = tk.Text(dialog_frame, width=35, height=4, font=("微软雅黑", 10))
        desc_text.grid(row=1, column=1, pady=5, padx=10)

        ttk.Label(dialog_frame, text="截止日期:").grid(row=2, column=0, sticky=tk.W, pady=5)
        date_frame = ttk.Frame(dialog_frame)
        date_frame.grid(row=2, column=1, sticky=tk.W, pady=5, padx=10)
        
        date_entry = DateEntry(date_frame, width=15, background='darkblue', foreground='white', 
                                borderwidth=2, locale='zh_CN', date_pattern='yyyy-MM-dd')
        date_entry.pack(side=tk.LEFT)
        
        no_date_var = tk.BooleanVar(value=False)
        
        def toggle_date():
            if no_date_var.get():
                date_entry.configure(state='disabled')
            else:
                date_entry.configure(state='normal')
        
        no_date_cb = ttk.Checkbutton(date_frame, text="无截止时间", variable=no_date_var, command=toggle_date)
        no_date_cb.pack(side=tk.LEFT, padx=10)

        ttk.Label(dialog_frame, text="优先级:").grid(row=3, column=0, sticky=tk.W, pady=5)
        priority_var = tk.StringVar(value="medium")
        priority_frame = ttk.Frame(dialog_frame)
        priority_frame.grid(row=3, column=1, sticky=tk.W, pady=5, padx=10)
        ttk.Radiobutton(priority_frame, text="高", variable=priority_var, value="high").pack(side=tk.LEFT)
        ttk.Radiobutton(priority_frame, text="中", variable=priority_var, value="medium").pack(side=tk.LEFT)
        ttk.Radiobutton(priority_frame, text="低", variable=priority_var, value="low").pack(side=tk.LEFT)

        ttk.Label(dialog_frame, text="分类:").grid(row=4, column=0, sticky=tk.W, pady=5)
        category_var = tk.StringVar(value="工作")
        category_frame = ttk.Frame(dialog_frame)
        category_frame.grid(row=4, column=1, sticky=tk.W, pady=5, padx=10)
        ttk.Radiobutton(category_frame, text="学习", variable=category_var, value="学习").pack(side=tk.LEFT)
        ttk.Radiobutton(category_frame, text="工作", variable=category_var, value="工作").pack(side=tk.LEFT)
        ttk.Radiobutton(category_frame, text="生活", variable=category_var, value="生活").pack(side=tk.LEFT)

        if self.editing_task:
            title_entry.insert(0, self.editing_task.title)
            if self.editing_task.description:
                desc_text.insert(tk.END, self.editing_task.description)
            if self.editing_task.due_date:
                date_entry.set_date(self.editing_task.due_date)
            else:
                no_date_var.set(True)
                toggle_date()
            priority_var.set(self.editing_task.priority)
            category_var.set(self.editing_task.category)

        btn_frame = ttk.Frame(dialog_frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=20)

        def save_task():
            task_title = title_entry.get().strip()
            if not task_title:
                messagebox.showwarning("提示", "请输入任务标题")
                return

            due_date = None
            if not no_date_var.get():
                try:
                    due_date = date_entry.get_date().strftime("%Y-%m-%d")
                except:
                    due_date = None

            description = desc_text.get("1.0", tk.END).strip()

            if self.editing_task:
                self.manager.update_task(
                    self.editing_task.id,
                    title=task_title,
                    description=description,
                    due_date=due_date,
                    priority=priority_var.get(),
                    category=category_var.get()
                )
            else:
                self.manager.add_task(
                    title=task_title,
                    description=description,
                    due_date=due_date,
                    priority=priority_var.get(),
                    category=category_var.get()
                )

            self.refresh_lists()
            dialog.destroy()

        ttk.Button(btn_frame, text="保存", command=save_task).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="取消", command=dialog.destroy).pack(side=tk.LEFT, padx=10)

        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - dialog.winfo_reqwidth()) // 2
        y = (dialog.winfo_screenheight() - dialog.winfo_reqheight()) // 2
        dialog.geometry(f"+{x}+{y}")

    def delete_selected_task(self):
        task = self.get_selected_task()
        if not task:
            messagebox.showwarning("提示", "请先选择一个任务")
            return

        if messagebox.askyesno("确认删除", f"确定要删除任务「{task.title}」吗？"):
            self.manager.delete_task(task.id)
            self.selected_task_id = None
            self.refresh_lists()

    def toggle_selected_task(self):
        task = self.get_selected_task()
        if not task:
            messagebox.showwarning("提示", "请先选择一个任务")
            return

        self.manager.toggle_task_completion(task.id)
        self.refresh_lists()
