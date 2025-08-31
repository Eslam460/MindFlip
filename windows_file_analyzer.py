#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
محلل الملفات المقررة في Windows
Windows Read-Only File Analyzer
"""

import os
import sys
import platform
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter.scrolledtext import ScrolledText
import json
from datetime import datetime
from pathlib import Path
import threading
import queue

class WindowsFileAnalyzer:
    def __init__(self, root):
        self.root = root
        self.root.title("محلل الملفات المقررة في Windows - Windows Read-Only File Analyzer")
        self.root.geometry("1200x800")
        self.root.configure(bg='#2c3e50')
        
        # متغيرات التطبيق
        self.analysis_queue = queue.Queue()
        self.is_analyzing = False
        self.analysis_results = []
        
        # إعداد الواجهة
        self.setup_ui()
        self.setup_styles()
        
    def setup_styles(self):
        """إعداد أنماط الواجهة"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # تخصيص الألوان
        style.configure('Title.TLabel', 
                       background='#2c3e50', 
                       foreground='#ecf0f1', 
                       font=('Arial', 16, 'bold'))
        
        style.configure('Header.TLabel', 
                       background='#34495e', 
                       foreground='#ecf0f1', 
                       font=('Arial', 12, 'bold'))
        
        style.configure('Custom.TButton', 
                       background='#3498db', 
                       foreground='white',
                       font=('Arial', 10, 'bold'))
        
        style.configure('Success.TButton', 
                       background='#27ae60', 
                       foreground='white',
                       font=('Arial', 10, 'bold'))
        
        style.configure('Warning.TButton', 
                       background='#f39c12', 
                       foreground='white',
                       font=('Arial', 10, 'bold'))
        
    def setup_ui(self):
        """إعداد عناصر الواجهة"""
        # العنوان الرئيسي
        title_frame = tk.Frame(self.root, bg='#2c3e50')
        title_frame.pack(fill='x', padx=20, pady=20)
        
        title_label = tk.Label(title_frame, 
                              text="🔍 محلل الملفات المقررة في Windows", 
                              font=('Arial', 20, 'bold'),
                              bg='#2c3e50', 
                              fg='#ecf0f1')
        title_label.pack()
        
        subtitle_label = tk.Label(title_frame, 
                                 text="Windows Read-Only File Analyzer", 
                                 font=('Arial', 14),
                                 bg='#2c3e50', 
                                 fg='#bdc3c7')
        subtitle_label.pack()
        
        # إطار التحكم
        control_frame = tk.Frame(self.root, bg='#34495e', relief='raised', bd=2)
        control_frame.pack(fill='x', padx=20, pady=10)
        
        # أزرار التحكم
        button_frame = tk.Frame(control_frame, bg='#34495e')
        button_frame.pack(pady=20)
        
        self.analyze_btn = tk.Button(button_frame, 
                                    text="🔍 بدء التحليل", 
                                    command=self.start_analysis,
                                    font=('Arial', 12, 'bold'),
                                    bg='#3498db', 
                                    fg='white',
                                    relief='raised',
                                    bd=3,
                                    padx=20,
                                    pady=10)
        self.analyze_btn.pack(side='left', padx=10)
        
        self.stop_btn = tk.Button(button_frame, 
                                 text="⏹️ إيقاف التحليل", 
                                 command=self.stop_analysis,
                                 font=('Arial', 12, 'bold'),
                                 bg='#e74c3c', 
                                 fg='white',
                                 relief='raised',
                                 bd=3,
                                 padx=20,
                                 pady=10,
                                 state='disabled')
        self.stop_btn.pack(side='left', padx=10)
        
        self.export_btn = tk.Button(button_frame, 
                                   text="💾 تصدير النتائج", 
                                   command=self.export_results,
                                   font=('Arial', 12, 'bold'),
                                   bg='#27ae60', 
                                   fg='white',
                                   relief='raised',
                                   bd=3,
                                   padx=20,
                                   pady=10,
                                   state='disabled')
        self.export_btn.pack(side='left', padx=10)
        
        self.clear_btn = tk.Button(button_frame, 
                                  text="🗑️ مسح النتائج", 
                                  command=self.clear_results,
                                  font=('Arial', 12, 'bold'),
                                  bg='#f39c12', 
                                  fg='white',
                                  relief='raised',
                                  bd=3,
                                  padx=20,
                                  pady=10)
        self.clear_btn.pack(side='left', padx=10)
        
        # شريط التقدم
        progress_frame = tk.Frame(self.root, bg='#2c3e50')
        progress_frame.pack(fill='x', padx=20, pady=10)
        
        self.progress_label = tk.Label(progress_frame, 
                                      text="جاهز للتحليل", 
                                      font=('Arial', 10),
                                      bg='#2c3e50', 
                                      fg='#ecf0f1')
        self.progress_label.pack()
        
        self.progress_bar = ttk.Progressbar(progress_frame, 
                                           mode='indeterminate',
                                           length=400)
        self.progress_bar.pack(pady=5)
        
        # إطار النتائج
        results_frame = tk.Frame(self.root, bg='#2c3e50')
        results_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # عنوان النتائج
        results_title = tk.Label(results_frame, 
                                text="📊 نتائج التحليل", 
                                font=('Arial', 14, 'bold'),
                                bg='#2c3e50', 
                                fg='#ecf0f1')
        results_title.pack()
        
        # إطار الإحصائيات
        stats_frame = tk.Frame(results_frame, bg='#34495e', relief='sunken', bd=2)
        stats_frame.pack(fill='x', pady=10)
        
        self.stats_text = tk.Text(stats_frame, 
                                 height=4, 
                                 font=('Arial', 10),
                                 bg='#34495e', 
                                 fg='#ecf0f1',
                                 relief='flat')
        self.stats_text.pack(fill='x', padx=10, pady=10)
        
        # إطار تفاصيل الملفات
        files_frame = tk.Frame(results_frame, bg='#34495e', relief='sunken', bd=2)
        files_frame.pack(fill='both', expand=True, pady=10)
        
        files_title = tk.Label(files_frame, 
                              text="📁 تفاصيل الملفات المقررة", 
                              font=('Arial', 12, 'bold'),
                              bg='#34495e', 
                              fg='#ecf0f1')
        files_title.pack(pady=5)
        
        # شريط البحث
        search_frame = tk.Frame(files_frame, bg='#34495e')
        search_frame.pack(fill='x', padx=10, pady=5)
        
        search_label = tk.Label(search_frame, 
                               text="🔍 بحث:", 
                               font=('Arial', 10),
                               bg='#34495e', 
                               fg='#ecf0f1')
        search_label.pack(side='left')
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_results)
        search_entry = tk.Entry(search_frame, 
                               textvariable=self.search_var,
                               font=('Arial', 10),
                               bg='#ecf0f1',
                               fg='#2c3e50',
                               relief='sunken',
                               bd=2)
        search_entry.pack(side='left', padx=10, fill='x', expand=True)
        
        # جدول النتائج
        columns = ('المسار', 'الحجم', 'النوع', 'تاريخ الإنشاء', 'تاريخ التعديل', 'الصلاحيات')
        self.tree = ttk.Treeview(files_frame, columns=columns, show='headings', height=15)
        
        # تعيين عناوين الأعمدة
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor='center')
        
        # إضافة شريط التمرير
        tree_scroll = ttk.Scrollbar(files_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)
        
        self.tree.pack(side='left', fill='both', expand=True, padx=10, pady=10)
        tree_scroll.pack(side='right', fill='y', pady=10)
        
        # إطار الحالة
        status_frame = tk.Frame(self.root, bg='#2c3e50')
        status_frame.pack(fill='x', padx=20, pady=5)
        
        self.status_label = tk.Label(status_frame, 
                                    text="جاهز", 
                                    font=('Arial', 9),
                                    bg='#2c3e50', 
                                    fg='#bdc3c7')
        self.status_label.pack(side='left')
        
        # تحديث الواجهة
        self.update_ui()
        
    def update_ui(self):
        """تحديث حالة الواجهة"""
        if self.is_analyzing:
            self.analyze_btn.config(state='disabled')
            self.stop_btn.config(state='normal')
            self.progress_bar.start()
        else:
            self.analyze_btn.config(state='normal')
            self.stop_btn.config(state='disabled')
            self.progress_bar.stop()
            
        if self.analysis_results:
            self.export_btn.config(state='normal')
        else:
            self.export_btn.config(state='disabled')
            
        self.root.after(100, self.update_ui)
        
    def start_analysis(self):
        """بدء تحليل الملفات"""
        if not self.is_analyzing:
            self.is_analyzing = True
            self.analysis_results = []
            self.clear_tree()
            self.update_status("جاري بدء التحليل...")
            
            # بدء التحليل في خيط منفصل
            analysis_thread = threading.Thread(target=self.analyze_files, daemon=True)
            analysis_thread.start()
            
    def stop_analysis(self):
        """إيقاف التحليل"""
        self.is_analyzing = False
        self.update_status("تم إيقاف التحليل")
        
    def analyze_files(self):
        """تحليل الملفات المقررة"""
        try:
            self.update_progress("جاري البحث عن الملفات المقررة...")
            
            # البحث عن الملفات المقررة
            read_only_files = []
            total_files = 0
            
            # البحث في محركات الأقراص المتاحة
            drives = self.get_available_drives()
            
            for drive in drives:
                if not self.is_analyzing:
                    break
                    
                self.update_progress(f"جاري فحص محرك الأقراص {drive}...")
                
                try:
                    for root, dirs, files in os.walk(drive):
                        if not self.is_analyzing:
                            break
                            
                        total_files += len(files)
                        
                        for file in files:
                            if not self.is_analyzing:
                                break
                                
                            try:
                                file_path = os.path.join(root, file)
                                if self.is_read_only(file_path):
                                    file_info = self.get_file_info(file_path)
                                    read_only_files.append(file_info)
                                    
                                    # إضافة الملف إلى الجدول
                                    self.add_file_to_tree(file_info)
                                    
                            except (PermissionError, OSError):
                                continue
                                
                except (PermissionError, OSError):
                    continue
                    
            self.analysis_results = read_only_files
            self.update_progress(f"تم العثور على {len(read_only_files)} ملف مقرر من أصل {total_files} ملف")
            self.update_stats()
            self.update_status("اكتمل التحليل")
            
        except Exception as e:
            self.update_progress(f"خطأ في التحليل: {str(e)}")
            self.update_status("حدث خطأ في التحليل")
        finally:
            self.is_analyzing = False
            
    def get_available_drives(self):
        """الحصول على محركات الأقراص المتاحة"""
        if platform.system() == "Windows":
            import string
            drives = []
            for letter in string.ascii_uppercase:
                drive = f"{letter}:\\"
                if os.path.exists(drive):
                    drives.append(drive)
            return drives
        else:
            return ["/"]
            
    def is_read_only(self, file_path):
        """التحقق من أن الملف مقرر"""
        try:
            # التحقق من الصلاحيات
            if platform.system() == "Windows":
                import stat
                file_stat = os.stat(file_path)
                return not bool(file_stat.st_mode & stat.S_IWRITE)
            else:
                # في Linux/Unix
                return not os.access(file_path, os.W_OK)
        except:
            return False
            
    def get_file_info(self, file_path):
        """الحصول على معلومات الملف"""
        try:
            stat_info = os.stat(file_path)
            
            # تحويل الحجم إلى تنسيق مقروء
            size = stat_info.st_size
            if size < 1024:
                size_str = f"{size} B"
            elif size < 1024 * 1024:
                size_str = f"{size / 1024:.1f} KB"
            elif size < 1024 * 1024 * 1024:
                size_str = f"{size / (1024 * 1024):.1f} MB"
            else:
                size_str = f"{size / (1024 * 1024 * 1024):.1f} GB"
                
            # الحصول على نوع الملف
            file_ext = os.path.splitext(file_path)[1].lower()
            if file_ext:
                file_type = file_ext
            else:
                file_type = "بدون امتداد"
                
            return {
                'path': file_path,
                'size': size_str,
                'size_bytes': size,
                'type': file_type,
                'created': datetime.fromtimestamp(stat_info.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
                'modified': datetime.fromtimestamp(stat_info.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
                'permissions': self.get_permissions_string(stat_info.st_mode)
            }
        except:
            return None
            
    def get_permissions_string(self, mode):
        """الحصول على سلسلة الصلاحيات"""
        if platform.system() == "Windows":
            if mode & 0o400:
                return "قراءة"
            else:
                return "مقرر"
        else:
            perms = []
            perms.append('r' if mode & 0o400 else '-')
            perms.append('w' if mode & 0o200 else '-')
            perms.append('x' if mode & 0o100 else '-')
            return ''.join(perms)
            
    def add_file_to_tree(self, file_info):
        """إضافة ملف إلى الجدول"""
        if file_info:
            self.root.after(0, lambda: self.tree.insert('', 'end', values=(
                file_info['path'],
                file_info['size'],
                file_info['type'],
                file_info['created'],
                file_info['modified'],
                file_info['permissions']
            )))
            
    def clear_tree(self):
        """مسح الجدول"""
        for item in self.tree.get_children():
            self.tree.delete(item)
            
    def update_progress(self, message):
        """تحديث رسالة التقدم"""
        self.root.after(0, lambda: self.progress_label.config(text=message))
        
    def update_status(self, message):
        """تحديث رسالة الحالة"""
        self.root.after(0, lambda: self.status_label.config(text=message))
        
    def update_stats(self):
        """تحديث الإحصائيات"""
        if self.analysis_results:
            total_size = sum(f['size_bytes'] for f in self.analysis_results)
            
            if total_size < 1024:
                total_size_str = f"{total_size} B"
            elif total_size < 1024 * 1024:
                total_size_str = f"{total_size / 1024:.1f} KB"
            elif total_size < 1024 * 1024 * 1024:
                total_size_str = f"{total_size / (1024 * 1024):.1f} MB"
            else:
                total_size_str = f"{total_size / (1024 * 1024 * 1024):.1f} GB"
                
            stats_text = f"""
📊 إحصائيات التحليل:
• إجمالي الملفات المقررة: {len(self.analysis_results)}
• إجمالي الحجم: {total_size_str}
• تاريخ التحليل: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
• نظام التشغيل: {platform.system()} {platform.release()}
            """
            
            self.root.after(0, lambda: self.stats_text.delete(1.0, tk.END))
            self.root.after(0, lambda: self.stats_text.insert(1.0, stats_text))
            
    def filter_results(self, *args):
        """تصفية النتائج حسب البحث"""
        search_term = self.search_var.get().lower()
        
        # مسح الجدول
        self.clear_tree()
        
        # إعادة إضافة الملفات المطابقة
        for file_info in self.analysis_results:
            if (search_term in file_info['path'].lower() or 
                search_term in file_info['type'].lower() or
                search_term in file_info['size'].lower()):
                self.add_file_to_tree(file_info)
                
    def export_results(self):
        """تصدير النتائج إلى ملف"""
        if not self.analysis_results:
            messagebox.showwarning("تحذير", "لا توجد نتائج للتصدير")
            return
            
        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("Text files", "*.txt"), ("All files", "*.*")],
            title="حفظ النتائج"
        )
        
        if file_path:
            try:
                if file_path.endswith('.json'):
                    # تصدير كـ JSON
                    export_data = {
                        'analysis_date': datetime.now().isoformat(),
                        'system_info': {
                            'platform': platform.system(),
                            'release': platform.release(),
                            'machine': platform.machine()
                        },
                        'total_files': len(self.analysis_results),
                        'files': self.analysis_results
                    }
                    
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(export_data, f, ensure_ascii=False, indent=2)
                        
                else:
                    # تصدير كـ نص
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(f"نتائج تحليل الملفات المقررة في Windows\n")
                        f.write(f"تاريخ التحليل: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                        f.write(f"إجمالي الملفات: {len(self.analysis_results)}\n")
                        f.write("=" * 80 + "\n\n")
                        
                        for file_info in self.analysis_results:
                            f.write(f"المسار: {file_info['path']}\n")
                            f.write(f"الحجم: {file_info['size']}\n")
                            f.write(f"النوع: {file_info['type']}\n")
                            f.write(f"تاريخ الإنشاء: {file_info['created']}\n")
                            f.write(f"تاريخ التعديل: {file_info['modified']}\n")
                            f.write(f"الصلاحيات: {file_info['permissions']}\n")
                            f.write("-" * 50 + "\n")
                            
                messagebox.showinfo("نجح", f"تم تصدير النتائج إلى:\n{file_path}")
                
            except Exception as e:
                messagebox.showerror("خطأ", f"فشل في تصدير النتائج:\n{str(e)}")
                
    def clear_results(self):
        """مسح النتائج"""
        self.analysis_results = []
        self.clear_tree()
        self.stats_text.delete(1.0, tk.END)
        self.update_status("تم مسح النتائج")

def main():
    """الدالة الرئيسية"""
    # التحقق من نظام التشغيل
    if platform.system() != "Windows":
        print("هذا التطبيق مصمم خصيصاً لنظام Windows")
        print("This application is designed specifically for Windows")
        return
        
    # إنشاء النافذة الرئيسية
    root = tk.Tk()
    app = WindowsFileAnalyzer(root)
    
    # تشغيل التطبيق
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\nتم إغلاق التطبيق")
        print("Application closed")

if __name__ == "__main__":
    main()