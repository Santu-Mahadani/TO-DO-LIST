import json
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import font as tkfont
from datetime import datetime

DATA_FILE = Path(__file__).with_name('tasks.json')

class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title('Daily Task Manager')
        self.root.geometry('980x640')
        self.root.minsize(860, 560)
        self.root.configure(bg='#0f172a')

        self.tasks = []
        self.filter_var = tk.StringVar(value='All')
        self.status_var = tk.StringVar(value='Ready')
        self.search_var = tk.StringVar()
        self.priority_var = tk.StringVar(value='Medium')

        self.setup_style()
        self.load_tasks()
        self.build_ui()
        self.refresh_task_list()
        self.update_summary()

        self.search_var.trace_add('write', lambda *_: self.refresh_task_list())

    def setup_style(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Card.TFrame', background='#111827')
        style.configure('Panel.TFrame', background='#1e293b')
        style.configure('Accent.TButton', background='#22c55e', foreground='white', borderwidth=0, focusthickness=3, focuscolor='none', padding=10)
        style.map('Accent.TButton', background=[('active', '#16a34a')])
        style.configure('Muted.TButton', background='#334155', foreground='white', borderwidth=0, padding=10)
        style.map('Muted.TButton', background=[('active', '#475569')])
        style.configure('Treeview', background='#0f172a', fieldbackground='#0f172a', foreground='white', rowheight=34, bordercolor='#334155', borderwidth=0)
        style.configure('Treeview.Heading', background='#1e293b', foreground='#e2e8f0', relief='flat')
        style.map('Treeview.Heading', background=[('active', '#334155')])
        style.configure('TCombobox', fieldbackground='#0f172a', background='#0f172a', foreground='white')
        style.configure('TRadiobutton', background='#111827', foreground='white')
        style.configure('TLabel', background='#111827', foreground='white')

    def build_ui(self):
        title_font = tkfont.Font(family='Segoe UI', size=22, weight='bold')
        body_font = tkfont.Font(family='Segoe UI', size=10)

        main = tk.Frame(self.root, bg='#0f172a')
        main.pack(fill='both', expand=True, padx=18, pady=18)

        header = tk.Frame(main, bg='#0f172a')
        header.pack(fill='x', pady=(0, 14))
        tk.Label(header, text='Daily Task Manager', font=title_font, fg='white', bg='#0f172a').pack(side='left')
        tk.Label(header, text='Plan, track, and finish your everyday work', font=body_font, fg='#94a3b8', bg='#0f172a').pack(side='left', padx=16, pady=(10, 0))

        content = tk.Frame(main, bg='#0f172a')
        content.pack(fill='both', expand=True)
        content.grid_columnconfigure(0, weight=0)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        left = tk.Frame(content, bg='#111827', bd=0, highlightthickness=1, highlightbackground='#334155')
        left.grid(row=0, column=0, sticky='ns', padx=(0, 14))
        left.configure(width=300)
        left.pack_propagate(False)

        right = tk.Frame(content, bg='#111827', bd=0, highlightthickness=1, highlightbackground='#334155')
        right.grid(row=0, column=1, sticky='nsew')

        self.build_left_panel(left)
        self.build_right_panel(right)

    def build_left_panel(self, parent):
        tk.Label(parent, text='Add a task', font=('Segoe UI', 16, 'bold'), fg='white', bg='#111827').pack(anchor='w', padx=16, pady=(16, 10))

        tk.Label(parent, text='Task title', fg='#cbd5e1', bg='#111827').pack(anchor='w', padx=16)
        self.title_entry = tk.Entry(parent, font=('Segoe UI', 11), bg='#0f172a', fg='white', insertbackground='white', relief='flat')
        self.title_entry.pack(fill='x', padx=16, pady=(6, 12), ipady=8)

        tk.Label(parent, text='Description', fg='#cbd5e1', bg='#111827').pack(anchor='w', padx=16)
        self.desc_text = tk.Text(parent, height=5, font=('Segoe UI', 10), bg='#0f172a', fg='white', insertbackground='white', relief='flat')
        self.desc_text.pack(fill='x', padx=16, pady=(6, 12))

        tk.Label(parent, text='Priority', fg='#cbd5e1', bg='#111827').pack(anchor='w', padx=16)
        priority_combo = ttk.Combobox(parent, textvariable=self.priority_var, values=['Low', 'Medium', 'High'], state='readonly')
        priority_combo.pack(fill='x', padx=16, pady=(6, 12), ipady=4)

        tk.Label(parent, text='Due date (YYYY-MM-DD)', fg='#cbd5e1', bg='#111827').pack(anchor='w', padx=16)
        self.due_entry = tk.Entry(parent, font=('Segoe UI', 11), bg='#0f172a', fg='white', insertbackground='white', relief='flat')
        self.due_entry.pack(fill='x', padx=16, pady=(6, 14), ipady=8)

        button_row = tk.Frame(parent, bg='#111827')
        button_row.pack(fill='x', padx=16, pady=(4, 10))
        ttk.Button(button_row, text='Add task', style='Accent.TButton', command=self.add_task).pack(side='left', expand=True, fill='x', padx=(0, 6))
        ttk.Button(button_row, text='Clear', style='Muted.TButton', command=self.clear_inputs).pack(side='left', expand=True, fill='x', padx=(6, 0))

        tk.Label(parent, text='Filter', font=('Segoe UI', 13, 'bold'), fg='white', bg='#111827').pack(anchor='w', padx=16, pady=(12, 6))
        filter_box = tk.Frame(parent, bg='#111827')
        filter_box.pack(fill='x', padx=16)
        for label in ['All', 'Pending', 'Done']:
            ttk.Radiobutton(filter_box, text=label, value=label, variable=self.filter_var, command=self.refresh_task_list).pack(side='left', padx=(0, 10))

        tk.Label(parent, text='Search', fg='#cbd5e1', bg='#111827').pack(anchor='w', padx=16, pady=(14, 0))
        search_entry = tk.Entry(parent, textvariable=self.search_var, font=('Segoe UI', 11), bg='#0f172a', fg='white', insertbackground='white', relief='flat')
        search_entry.pack(fill='x', padx=16, pady=(6, 12), ipady=8)

        self.summary_label = tk.Label(parent, text='', justify='left', fg='#93c5fd', bg='#111827', font=('Segoe UI', 10))
        self.summary_label.pack(anchor='w', padx=16, pady=(8, 10))

        self.status_label = tk.Label(parent, textvariable=self.status_var, wraplength=250, justify='left', fg='#94a3b8', bg='#111827', font=('Segoe UI', 10))
        self.status_label.pack(anchor='w', padx=16, pady=(0, 16))

    def build_right_panel(self, parent):
        top = tk.Frame(parent, bg='#111827')
        top.pack(fill='x', padx=16, pady=(16, 10))
        tk.Label(top, text='Task list', font=('Segoe UI', 16, 'bold'), fg='white', bg='#111827').pack(side='left')

        actions = tk.Frame(top, bg='#111827')
        actions.pack(side='right')
        ttk.Button(actions, text='Mark done', style='Accent.TButton', command=self.mark_done).pack(side='left', padx=4)
        ttk.Button(actions, text='Mark pending', style='Muted.TButton', command=self.mark_pending).pack(side='left', padx=4)
        ttk.Button(actions, text='Delete', style='Muted.TButton', command=self.delete_task).pack(side='left', padx=4)

        columns = ('title', 'priority', 'due', 'status', 'created')
        self.tree = ttk.Treeview(parent, columns=columns, show='headings', selectmode='browse')
        for col, text, width in [
            ('title', 'Title', 260),
            ('priority', 'Priority', 90),
            ('due', 'Due date', 110),
            ('status', 'Status', 90),
            ('created', 'Created', 140),
        ]:
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor='center')
        self.tree.column('title', anchor='w')
        self.tree.pack(fill='both', expand=True, padx=16, pady=(0, 8))
        self.tree.bind('<<TreeviewSelect>>', self.show_selected_details)
        self.tree.bind('<Double-1>', lambda e: self.toggle_selected_status())

        details = tk.LabelFrame(parent, text='Selected task details', bg='#111827', fg='white', bd=1, highlightthickness=0)
        details.pack(fill='x', padx=16, pady=(0, 16))
        self.details_text = tk.Text(details, height=6, font=('Consolas', 10), bg='#0f172a', fg='#e2e8f0', relief='flat', wrap='word')
        self.details_text.pack(fill='x', padx=10, pady=10)
        self.details_text.insert('1.0', 'Select any task to view its full details here.')
        self.details_text.configure(state='disabled')

    def add_task(self):
        title = self.title_entry.get().strip()
        description = self.desc_text.get('1.0', 'end').strip()
        due_date = self.due_entry.get().strip()
        priority = self.priority_var.get().strip() or 'Medium'

        if not title:
            messagebox.showerror('Missing title', 'Please enter a task title.')
            return

        if due_date:
            try:
                datetime.strptime(due_date, '%Y-%m-%d')
            except ValueError:
                messagebox.showerror('Invalid date', 'Use date format YYYY-MM-DD.')
                return

        task = {
            'id': datetime.now().strftime('%Y%m%d%H%M%S%f'),
            'title': title,
            'description': description,
            'priority': priority,
            'due_date': due_date or '-',
            'status': 'Pending',
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M')
        }
        self.tasks.append(task)
        self.save_tasks()
        self.clear_inputs()
        self.refresh_task_list()
        self.update_summary()
        self.status_var.set(f"Added task: {title}")

    def clear_inputs(self):
        self.title_entry.delete(0, 'end')
        self.desc_text.delete('1.0', 'end')
        self.due_entry.delete(0, 'end')
        self.priority_var.set('Medium')

    def refresh_task_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        current_filter = self.filter_var.get()
        search_text = self.search_var.get().strip().lower()

        filtered = []
        for task in self.tasks:
            if current_filter == 'Pending' and task['status'] != 'Pending':
                continue
            if current_filter == 'Done' and task['status'] != 'Done':
                continue
            hay = f"{task['title']} {task['description']} {task['priority']} {task['due_date']}".lower()
            if search_text and search_text not in hay:
                continue
            filtered.append(task)

        priority_rank = {'High': 0, 'Medium': 1, 'Low': 2}
        filtered.sort(key=lambda t: (t['status'] == 'Done', priority_rank.get(t['priority'], 1), t['due_date']))

        for task in filtered:
            self.tree.insert('', 'end', iid=task['id'], values=(task['title'], task['priority'], task['due_date'], task['status'], task['created_at']))

        self.update_summary()
        if not filtered:
            self.status_var.set('No tasks match the current filter.')

    def update_summary(self):
        total = len(self.tasks)
        done = sum(1 for t in self.tasks if t['status'] == 'Done')
        pending = total - done
        high = sum(1 for t in self.tasks if t['priority'] == 'High' and t['status'] == 'Pending')
        self.summary_label.config(text=f'Total tasks: {total}\nPending: {pending}\nDone: {done}\nHigh priority open: {high}')

    def get_selected_task(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo('Select a task', 'Please select a task first.')
            return None
        task_id = selected[0]
        for task in self.tasks:
            if task['id'] == task_id:
                return task
        return None

    def show_selected_details(self, event=None):
        task = self.get_selected_task_silent()
        if not task:
            return
        details = (
            f"Title: {task['title']}\n"
            f"Priority: {task['priority']}\n"
            f"Due date: {task['due_date']}\n"
            f"Status: {task['status']}\n"
            f"Created: {task['created_at']}\n\n"
            f"Description:\n{task['description'] or '-'}"
        )
        self.details_text.configure(state='normal')
        self.details_text.delete('1.0', 'end')
        self.details_text.insert('1.0', details)
        self.details_text.configure(state='disabled')

    def get_selected_task_silent(self):
        selected = self.tree.selection()
        if not selected:
            return None
        task_id = selected[0]
        return next((t for t in self.tasks if t['id'] == task_id), None)

    def mark_done(self):
        task = self.get_selected_task()
        if not task:
            return
        task['status'] = 'Done'
        self.save_tasks()
        self.refresh_task_list()
        self.status_var.set(f"Completed: {task['title']}")

    def mark_pending(self):
        task = self.get_selected_task()
        if not task:
            return
        task['status'] = 'Pending'
        self.save_tasks()
        self.refresh_task_list()
        self.status_var.set(f"Moved back to pending: {task['title']}")

    def toggle_selected_status(self):
        task = self.get_selected_task_silent()
        if not task:
            return
        task['status'] = 'Done' if task['status'] == 'Pending' else 'Pending'
        self.save_tasks()
        self.refresh_task_list()
        self.status_var.set(f"Toggled status: {task['title']} → {task['status']}")

    def delete_task(self):
        task = self.get_selected_task()
        if not task:
            return
        ok = messagebox.askyesno('Delete task', f"Delete '{task['title']}'?")
        if not ok:
            return
        self.tasks = [t for t in self.tasks if t['id'] != task['id']]
        self.save_tasks()
        self.refresh_task_list()
        self.update_summary()
        self.details_text.configure(state='normal')
        self.details_text.delete('1.0', 'end')
        self.details_text.insert('1.0', 'Select any task to view its full details here.')
        self.details_text.configure(state='disabled')
        self.status_var.set(f"Deleted task: {task['title']}")

    def save_tasks(self):
        try:
            DATA_FILE.write_text(json.dumps(self.tasks, indent=2), encoding='utf-8')
        except OSError as exc:
            messagebox.showerror('Save error', f'Could not save tasks.\n{exc}')

    def load_tasks(self):
        if not DATA_FILE.exists():
            return
        try:
            self.tasks = json.loads(DATA_FILE.read_text(encoding='utf-8'))
        except Exception:
            self.tasks = []


def main():
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()

if __name__ == '__main__':
    main()
