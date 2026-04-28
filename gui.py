import customtkinter as ctk
from tkinter import messagebox, ttk
import tkinter as tk
from password_manager import PasswordManager

# Set appearance mode and color theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class LoginFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.pm = controller.pm
        
        # Center frame content
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Main container
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.grid(row=0, column=0)
        
        # Title
        self.title_label = ctk.CTkLabel(
            self.container, 
            text="🔐 PASSWORD MANAGER", 
            font=ctk.CTkFont(size=32, weight="bold")
        )
        self.title_label.pack(pady=(0, 20))
        
        # Subtitle
        self.subtitle_label = ctk.CTkLabel(
            self.container,
            text="Secure Your Digital Life",
            font=ctk.CTkFont(size=14)
        )
        self.subtitle_label.pack(pady=(0, 40))
        
        if self.pm.is_first_time():
            self.setup_mode()
        else:
            self.login_mode()
    
    def setup_mode(self):
        """First time setup interface"""
        self.mode_label = ctk.CTkLabel(
            self.container,
            text="🎉 Welcome! First Time Setup",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.mode_label.pack(pady=(0, 20))
        
        self.info_label = ctk.CTkLabel(
            self.container,
            text="Create a master password to secure your vault",
            font=ctk.CTkFont(size=12)
        )
        self.info_label.pack(pady=(0, 30))
        
        # Password entry
        self.password_entry = ctk.CTkEntry(
            self.container,
            placeholder_text="Master Password",
            show="•",
            width=300,
            height=45
        )
        self.password_entry.pack(pady=10)
        
        self.confirm_entry = ctk.CTkEntry(
            self.container,
            placeholder_text="Confirm Password",
            show="•",
            width=300,
            height=45
        )
        self.confirm_entry.pack(pady=10)
        
        # Show password checkbox
        self.show_var = tk.BooleanVar()
        self.show_check = ctk.CTkCheckBox(
            self.container,
            text="Show Password",
            variable=self.show_var,
            command=self.toggle_password_visibility
        )
        self.show_check.pack(pady=10)
        
        # Setup button
        self.setup_btn = ctk.CTkButton(
            self.container,
            text="Create Vault",
            command=self.setup_vault,
            width=200,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.setup_btn.pack(pady=20)
    
    def login_mode(self):
        """Login interface"""
        self.mode_label = ctk.CTkLabel(
            self.container,
            text="🔐 Master Password Required",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.mode_label.pack(pady=(0, 30))
        
        # Password entry
        self.password_entry = ctk.CTkEntry(
            self.container,
            placeholder_text="Enter Master Password",
            show="•",
            width=300,
            height=45
        )
        self.password_entry.pack(pady=10)
        self.password_entry.bind("<Return>", lambda e: self.login())
        
        # Show password checkbox
        self.show_var = tk.BooleanVar()
        self.show_check = ctk.CTkCheckBox(
            self.container,
            text="Show Password",
            variable=self.show_var,
            command=self.toggle_password_visibility
        )
        self.show_check.pack(pady=10)
        
        # Login button
        self.login_btn = ctk.CTkButton(
            self.container,
            text="Unlock Vault",
            command=self.login,
            width=200,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.login_btn.pack(pady=20)
    
    def toggle_password_visibility(self):
        """Toggle password visibility"""
        if self.show_var.get():
            self.password_entry.configure(show="")
            if hasattr(self, 'confirm_entry'):
                self.confirm_entry.configure(show="")
        else:
            self.password_entry.configure(show="•")
            if hasattr(self, 'confirm_entry'):
                self.confirm_entry.configure(show="•")
    
    def setup_vault(self):
        """Handle first time setup"""
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()
        
        if not password:
            messagebox.showerror("Error", "Please enter a master password!")
            return
        
        if password != confirm:
            messagebox.showerror("Error", "Passwords do not match!")
            return
        
        if len(password) < 4:
            messagebox.showerror("Error", "Password must be at least 4 characters!")
            return
        
        self.pm.save_master_password(password)
        messagebox.showinfo("Success", "Vault created successfully!")
        self.controller.show_main_app()
    
    def login(self):
        """Handle login"""
        password = self.password_entry.get()
        
        if not password:
            messagebox.showerror("Error", "Please enter master password!")
            return
        
        if self.pm.verify_master_password(password):
            self.controller.show_main_app()
        else:
            messagebox.showerror("Error", "Incorrect master password!")

class MainApp(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.pm = controller.pm
        self.current_passwords = {}
        
        self.setup_ui()
        self.load_passwords()
    
    def setup_ui(self):
        """Setup main application UI"""
        # Configure grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Sidebar (Navigation)
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        
        # Logo/Title in sidebar
        self.logo_label = ctk.CTkLabel(
            self.sidebar,
            text="🔐 Password\nManager",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.logo_label.pack(pady=(30, 20))
        
        # Navigation buttons
        nav_items = [
            ("🏠 Dashboard", self.show_dashboard),
            ("➕ Add Password", self.show_add_password),
            ("🔍 View Passwords", self.show_view_passwords),
            ("📊 Statistics", self.show_statistics),
            ("⚙️ Settings", self.show_settings)
        ]
        
        for text, command in nav_items:
            btn = ctk.CTkButton(
                self.sidebar,
                text=text,
                command=command,
                font=ctk.CTkFont(size=14),
                fg_color="transparent",
                anchor="w",
                height=45
            )
            btn.pack(pady=5, padx=20, fill="x")
        
        # Logout button at bottom
        self.logout_btn = ctk.CTkButton(
            self.sidebar,
            text="🚪 Logout",
            command=self.controller.logout,
            font=ctk.CTkFont(size=14),
            fg_color="#c0392b",
            hover_color="#e74c3c",
            height=45
        )
        self.logout_btn.pack(pady=(20, 30), padx=20, fill="x", side="bottom")
        
        # Main content area
        self.main_content = ctk.CTkFrame(self, corner_radius=10)
        self.main_content.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_content.grid_columnconfigure(0, weight=1)
        self.main_content.grid_rowconfigure(0, weight=1)
        
        # Show dashboard by default
        self.show_dashboard()
    
    def clear_main_content(self):
        """Clear main content area"""
        for widget in self.main_content.winfo_children():
            widget.destroy()
    
    def show_dashboard(self):
        """Show dashboard view"""
        self.clear_main_content()
        
        # Header
        header = ctk.CTkLabel(
            self.main_content,
            text="Dashboard",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        header.pack(pady=(0, 20))
        
        # Stats cards
        stats = self.pm.get_statistics()
        stats_frame = ctk.CTkFrame(self.main_content)
        stats_frame.pack(fill="x", pady=20)
        stats_frame.grid_columnconfigure((0,1,2), weight=1)
        
        # Card 1: Total Passwords
        card1 = ctk.CTkFrame(stats_frame, corner_radius=10, fg_color="#2c3e50")
        card1.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(card1, text="🔐", font=ctk.CTkFont(size=40)).pack(pady=(20, 5))
        ctk.CTkLabel(card1, text="Total Passwords", font=ctk.CTkFont(size=12)).pack()
        ctk.CTkLabel(card1, text=str(stats['total']), font=ctk.CTkFont(size=32, weight="bold")).pack(pady=10)
        
        # Card 2: Strong Passwords
        card2 = ctk.CTkFrame(stats_frame, corner_radius=10, fg_color="#27ae60")
        card2.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(card2, text="💪", font=ctk.CTkFont(size=40)).pack(pady=(20, 5))
        ctk.CTkLabel(card2, text="Strong Passwords", font=ctk.CTkFont(size=12)).pack()
        ctk.CTkLabel(card2, text=str(stats['strong']), font=ctk.CTkFont(size=32, weight="bold")).pack(pady=10)
        
        # Card 3: Weak Passwords
        card3 = ctk.CTkFrame(stats_frame, corner_radius=10, fg_color="#e67e22")
        card3.grid(row=0, column=2, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(card3, text="⚠️", font=ctk.CTkFont(size=40)).pack(pady=(20, 5))
        ctk.CTkLabel(card3, text="Weak Passwords", font=ctk.CTkFont(size=12)).pack()
        ctk.CTkLabel(card3, text=str(stats['weak']), font=ctk.CTkFont(size=32, weight="bold")).pack(pady=10)
        
        # Recent passwords
        recent_label = ctk.CTkLabel(
            self.main_content,
            text="Recent Passwords",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        recent_label.pack(anchor="w", pady=(30, 10))
        
        # Treeview for recent passwords
        tree_frame = ctk.CTkFrame(self.main_content)
        tree_frame.pack(fill="both", expand=True, pady=10)
        
        # Create Treeview
        columns = ("Site", "Username", "Category", "Created")
        tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Load recent passwords (last 5)
        passwords = self.pm.get_all_passwords()
        for i, (site, info) in enumerate(list(passwords.items())[:5]):
            tree.insert("", "end", values=(
                site, 
                info['username'][:20], 
                info['category'],
                info['created_at'][:10]
            ))
    
    def show_add_password(self):
        """Show add password form"""
        self.clear_main_content()
        
        # Header
        header = ctk.CTkLabel(
            self.main_content,
            text="Add New Password",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        header.pack(pady=(0, 20))
        
        # Form frame
        form_frame = ctk.CTkFrame(self.main_content)
        form_frame.pack(pady=20, padx=40, fill="both", expand=True)
        
        # Website
        ctk.CTkLabel(form_frame, text="Website/App Name:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=(20, 5))
        self.site_entry = ctk.CTkEntry(form_frame, placeholder_text="e.g., Google, Facebook, etc.", height=40)
        self.site_entry.pack(fill="x", pady=(0, 15))
        
        # Username
        ctk.CTkLabel(form_frame, text="Username/Email:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=(0, 5))
        self.username_entry = ctk.CTkEntry(form_frame, placeholder_text="Your username or email", height=40)
        self.username_entry.pack(fill="x", pady=(0, 15))
        
        # Password with generator
        ctk.CTkLabel(form_frame, text="Password:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=(0, 5))
        
        password_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        password_frame.pack(fill="x", pady=(0, 15))
        password_frame.grid_columnconfigure(0, weight=1)
        
        self.password_entry = ctk.CTkEntry(password_frame, placeholder_text="Enter password", height=40, show="•")
        self.password_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        
        self.generate_btn = ctk.CTkButton(
            password_frame, 
            text="Generate", 
            command=self.generate_password,
            width=100,
            height=40
        )
        self.generate_btn.grid(row=0, column=1)
        
        # Show password checkbox
        self.show_pass_var = tk.BooleanVar()
        self.show_pass_check = ctk.CTkCheckBox(
            form_frame,
            text="Show Password",
            variable=self.show_pass_var,
            command=self.toggle_password_show
        )
        self.show_pass_check.pack(anchor="w", pady=(0, 15))
        
        # Category
        ctk.CTkLabel(form_frame, text="Category:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=(0, 5))
        self.category_combo = ctk.CTkComboBox(
            form_frame,
            values=["General", "Social Media", "Email", "Banking", "Work", "Entertainment", "Other"],
            height=40
        )
        self.category_combo.set("General")
        self.category_combo.pack(fill="x", pady=(0, 15))
        
        # Notes
        ctk.CTkLabel(form_frame, text="Notes (Optional):", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=(0, 5))
        self.notes_text = ctk.CTkTextbox(form_frame, height=80)
        self.notes_text.pack(fill="x", pady=(0, 20))
        
        # Buttons
        button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=(10, 20))
        
        self.save_btn = ctk.CTkButton(
            button_frame,
            text="Save Password",
            command=self.save_password,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.save_btn.pack(side="left", padx=(0, 10), expand=True, fill="x")
        
        self.clear_btn = ctk.CTkButton(
            button_frame,
            text="Clear Form",
            command=self.clear_form,
            height=45,
            fg_color="#7f8c8d",
            hover_color="#95a5a6"
        )
        self.clear_btn.pack(side="left", expand=True, fill="x")
    
    def show_view_passwords(self):
        """Show all passwords in a table"""
        self.clear_main_content()
        
        # Header
        header_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            header_frame,
            text="Saved Passwords",
            font=ctk.CTkFont(size=28, weight="bold")
        ).pack(side="left")
        
        # Search bar
        search_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        search_frame.pack(side="right")
        
        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Search...", width=200, height=35)
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda e: self.search_passwords())
        
        self.search_btn = ctk.CTkButton(
            search_frame,
            text="🔍",
            command=self.search_passwords,
            width=50,
            height=35
        )
        self.search_btn.pack(side="left")
        
        # Treeview frame
        tree_frame = ctk.CTkFrame(self.main_content)
        tree_frame.pack(fill="both", expand=True, pady=10)
        
        # Create Treeview with scrollbars
        columns = ("Site", "Username", "Category", "Password", "Created")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        # Configure columns
        column_widths = {"Site": 150, "Username": 150, "Category": 100, "Password": 150, "Created": 120}
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=column_widths.get(col, 120))
        
        # Add scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Bind double-click event
        self.tree.bind("<Double-1>", self.on_item_double_click)
        
        # Right-click menu
        self.context_menu = tk.Menu(self, tearoff=0)
        self.context_menu.add_command(label="Copy Password", command=self.copy_password)
        self.context_menu.add_command(label="Copy Username", command=self.copy_username)
        self.context_menu.add_command(label="Edit", command=self.edit_password)
        self.context_menu.add_command(label="Delete", command=self.delete_password)
        self.tree.bind("<Button-3>", self.show_context_menu)
        
        # Load passwords
        self.load_passwords()
    
    def show_statistics(self):
        """Show statistics and charts"""
        self.clear_main_content()
        
        # Header
        header = ctk.CTkLabel(
            self.main_content,
            text="Statistics",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        header.pack(pady=(0, 20))
        
        stats = self.pm.get_statistics()
        
        # Statistics cards
        stats_frame = ctk.CTkFrame(self.main_content)
        stats_frame.pack(fill="x", pady=20)
        stats_frame.grid_columnconfigure((0,1,2), weight=1)
        
        # Card: Total
        card1 = ctk.CTkFrame(stats_frame, corner_radius=10, fg_color="#3498db")
        card1.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(card1, text="Total Entries", font=ctk.CTkFont(size=14)).pack(pady=(20, 5))
        ctk.CTkLabel(card1, text=str(stats['total']), font=ctk.CTkFont(size=40, weight="bold")).pack(pady=10)
        
        # Card: Categories
        card2 = ctk.CTkFrame(stats_frame, corner_radius=10, fg_color="#2ecc71")
        card2.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(card2, text="Categories", font=ctk.CTkFont(size=14)).pack(pady=(20, 5))
        ctk.CTkLabel(card2, text=str(len(stats['categories'])), font=ctk.CTkFont(size=40, weight="bold")).pack(pady=10)
        
        # Card: Security Score
        security_score = int((stats['strong'] / stats['total'] * 100)) if stats['total'] > 0 else 100
        card3 = ctk.CTkFrame(stats_frame, corner_radius=10, fg_color="#e74c3c")
        card3.grid(row=0, column=2, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(card3, text="Security Score", font=ctk.CTkFont(size=14)).pack(pady=(20, 5))
        ctk.CTkLabel(card3, text=f"{security_score}%", font=ctk.CTkFont(size=40, weight="bold")).pack(pady=10)
        
        # Categories breakdown
        category_frame = ctk.CTkFrame(self.main_content)
        category_frame.pack(fill="both", expand=True, pady=20)
        
        ctk.CTkLabel(
            category_frame,
            text="Categories Breakdown",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w", pady=(10, 10))
        
        # Create a simple text display for categories
        categories_text = ctk.CTkTextbox(category_frame, height=200)
        categories_text.pack(fill="both", expand=True, pady=10)
        
        for category, count in stats['categories'].items():
            categories_text.insert("end", f"📁 {category}: {count} passwords\n")
        
        categories_text.configure(state="disabled")
    
    def show_settings(self):
        """Show settings interface"""
        self.clear_main_content()
        
        # Header
        header = ctk.CTkLabel(
            self.main_content,
            text="Settings",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        header.pack(pady=(0, 30))
        
        # Change master password section
        settings_frame = ctk.CTkFrame(self.main_content)
        settings_frame.pack(pady=20, padx=40, fill="both", expand=True)
        
        ctk.CTkLabel(
            settings_frame,
            text="Change Master Password",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w", pady=(20, 20))
        
        # Current password
        ctk.CTkLabel(settings_frame, text="Current Password:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=(0, 5))
        self.current_pass_entry = ctk.CTkEntry(settings_frame, placeholder_text="Enter current password", show="•", height=40)
        self.current_pass_entry.pack(fill="x", pady=(0, 15))
        
        # New password
        ctk.CTkLabel(settings_frame, text="New Password:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=(0, 5))
        self.new_pass_entry = ctk.CTkEntry(settings_frame, placeholder_text="Enter new password", show="•", height=40)
        self.new_pass_entry.pack(fill="x", pady=(0, 15))
        
        # Confirm password
        ctk.CTkLabel(settings_frame, text="Confirm New Password:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=(0, 5))
        self.confirm_pass_entry = ctk.CTkEntry(settings_frame, placeholder_text="Confirm new password", show="•", height=40)
        self.confirm_pass_entry.pack(fill="x", pady=(0, 20))
        
        # Change button
        self.change_pass_btn = ctk.CTkButton(
            settings_frame,
            text="Change Master Password",
            command=self.change_master_password,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.change_pass_btn.pack(pady=(10, 20))
        
        # Export section
        ctk.CTkLabel(
            settings_frame,
            text="Export Data",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(anchor="w", pady=(30, 20))
        
        self.export_btn = ctk.CTkButton(
            settings_frame,
            text="Export All Passwords",
            command=self.export_passwords,
            height=45,
            fg_color="#27ae60",
            hover_color="#2ecc71"
        )
        self.export_btn.pack(pady=(0, 30))
    
    def generate_password(self):
        """Generate a random password"""
        password = PasswordManager.generate_password()
        self.password_entry.delete(0, "end")
        self.password_entry.insert(0, password)
        # Copy to clipboard
        self.main_content.clipboard_clear()
        self.main_content.clipboard_append(password)
        messagebox.showinfo("Success", "Password generated and copied to clipboard!")
    
    def toggle_password_show(self):
        """Toggle password visibility"""
        if self.show_pass_var.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="•")
    
    def save_password(self):
        """Save password to vault"""
        site = self.site_entry.get().strip()
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        category = self.category_combo.get()
        notes = self.notes_text.get("1.0", "end-1c").strip()
        
        if not all([site, username, password]):
            messagebox.showerror("Error", "Please fill in all required fields!")
            return
        
        success, message = self.pm.add_password(site, username, password, category, notes)
        
        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_passwords()
        else:
            messagebox.showerror("Error", message)
    
    def clear_form(self):
        """Clear the add password form"""
        self.site_entry.delete(0, "end")
        self.username_entry.delete(0, "end")
        self.password_entry.delete(0, "end")
        self.category_combo.set("General")
        self.notes_text.delete("1.0", "end")
    
    def load_passwords(self):
        """Load passwords into the treeview"""
        if hasattr(self, 'tree'):
            # Clear existing items
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Load passwords
            self.current_passwords = self.pm.get_all_passwords()
            for site, info in self.current_passwords.items():
                self.tree.insert("", "end", values=(
                    site,
                    info['username'],
                    info['category'],
                    "•" * 10,
                    info['created_at'][:10]
                ), tags=(site,))
    
    def search_passwords(self):
        """Search passwords"""
        search_term = self.search_entry.get().strip().lower()
        
        if not hasattr(self, 'tree'):
            return
        
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        if search_term:
            results = self.pm.search_passwords(search_term)
            for result in results:
                self.tree.insert("", "end", values=(
                    result['site'],
                    result['username'],
                    result['category'],
                    "•" * 10,
                    ""
                ), tags=(result['site'],))
        else:
            self.load_passwords()
    
    def show_context_menu(self, event):
        """Show right-click context menu"""
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)
    
    def copy_password(self):
        """Copy password to clipboard"""
        selection = self.tree.selection()
        if selection:
            site = self.tree.item(selection[0])['values'][0]
            password_info = self.pm.get_password(site)
            if password_info:
                self.main_content.clipboard_clear()
                self.main_content.clipboard_append(password_info['password'])
                messagebox.showinfo("Success", f"Password for '{site}' copied to clipboard!")
    
    def copy_username(self):
        """Copy username to clipboard"""
        selection = self.tree.selection()
        if selection:
            site = self.tree.item(selection[0])['values'][0]
            password_info = self.pm.get_password(site)
            if password_info:
                self.main_content.clipboard_clear()
                self.main_content.clipboard_append(password_info['username'])
                messagebox.showinfo("Success", f"Username for '{site}' copied to clipboard!")
    
    def edit_password(self):
        """Edit selected password"""
        selection = self.tree.selection()
        if selection:
            site = self.tree.item(selection[0])['values'][0]
            self.show_edit_dialog(site)
    
    def delete_password(self):
        """Delete selected password"""
        selection = self.tree.selection()
        if selection:
            site = self.tree.item(selection[0])['values'][0]
            if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{site}'?"):
                success, message = self.pm.delete_password(site)
                if success:
                    messagebox.showinfo("Success", message)
                    self.load_passwords()
                else:
                    messagebox.showerror("Error", message)
    
    def on_item_double_click(self, event):
        """Handle double-click on tree item"""
        self.edit_password()
    
    def show_edit_dialog(self, site):
        """Show edit dialog for password"""
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Edit - {site}")
        dialog.geometry("500x600")
        dialog.resizable(False, False)
        
        # Center the dialog
        dialog.transient(self)
        dialog.grab_set()
        
        # Get current data
        current = self.pm.get_password(site)
        
        # Form
        frame = ctk.CTkFrame(dialog)
        frame.pack(padx=20, pady=20, fill="both", expand=True)
        
        ctk.CTkLabel(frame, text="Website:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=(10, 5))
        site_entry = ctk.CTkEntry(frame, height=40)
        site_entry.insert(0, site)
        site_entry.configure(state="disabled")
        site_entry.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(frame, text="Username:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=(0, 5))
        username_entry = ctk.CTkEntry(frame, height=40)
        username_entry.insert(0, current['username'])
        username_entry.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(frame, text="Password:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=(0, 5))
        password_frame = ctk.CTkFrame(frame, fg_color="transparent")
        password_frame.pack(fill="x", pady=(0, 15))
        password_frame.grid_columnconfigure(0, weight=1)
        
        password_entry = ctk.CTkEntry(password_frame, height=40, show="•")
        password_entry.insert(0, current['password'])
        password_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        
        gen_btn = ctk.CTkButton(
            password_frame,
            text="Generate",
            command=lambda: self.generate_and_set_password(password_entry),
            width=100,
            height=40
        )
        gen_btn.grid(row=0, column=1)
        
        ctk.CTkLabel(frame, text="Category:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=(0, 5))
        category_combo = ctk.CTkComboBox(
            frame,
            values=["General", "Social Media", "Email", "Banking", "Work", "Entertainment", "Other"],
            height=40
        )
        category_combo.set(current['category'])
        category_combo.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(frame, text="Notes:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=(0, 5))
        notes_text = ctk.CTkTextbox(frame, height=100)
        notes_text.insert("1.0", current['notes'])
        notes_text.pack(fill="x", pady=(0, 20))
        
        def save_changes():
            success, message = self.pm.update_password(
                site,
                username=username_entry.get(),
                password=password_entry.get(),
                category=category_combo.get(),
                notes=notes_text.get("1.0", "end-1c")
            )
            
            if success:
                messagebox.showinfo("Success", message)
                self.load_passwords()
                dialog.destroy()
            else:
                messagebox.showerror("Error", message)
        
        save_btn = ctk.CTkButton(
            frame,
            text="Save Changes",
            command=save_changes,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        save_btn.pack(fill="x", pady=(10, 0))
    
    def generate_and_set_password(self, entry):
        """Generate password and set it in entry"""
        password = PasswordManager.generate_password()
        entry.delete(0, "end")
        entry.insert(0, password)
        # Copy to clipboard
        self.main_content.clipboard_clear()
        self.main_content.clipboard_append(password)
        messagebox.showinfo("Success", "Password generated and copied to clipboard!")
    
    def change_master_password(self):
        """Change master password"""
        current = self.current_pass_entry.get()
        new = self.new_pass_entry.get()
        confirm = self.confirm_pass_entry.get()
        
        if not current or not new:
            messagebox.showerror("Error", "Please fill in all fields!")
            return
        
        if new != confirm:
            messagebox.showerror("Error", "New passwords do not match!")
            return
        
        if len(new) < 4:
            messagebox.showerror("Error", "Password must be at least 4 characters!")
            return
        
        success, message = self.pm.change_master_password(current, new)
        
        if success:
            messagebox.showinfo("Success", message)
            # Clear entries
            self.current_pass_entry.delete(0, "end")
            self.new_pass_entry.delete(0, "end")
            self.confirm_pass_entry.delete(0, "end")
        else:
            messagebox.showerror("Error", message)
    
    def export_passwords(self):
        """Export passwords to file"""
        from tkinter import filedialog
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile="passwords_export.json"
        )
        
        if filename:
            message = self.pm.export_passwords(filename)
            messagebox.showinfo("Success", message)

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.pm = PasswordManager()
        
        # Configure window
        self.title("🔐 Password Manager")
        self.geometry("1200x700")
        self.minsize(1000, 600)
        
        # Center window
        self.center_window()
        
        # Create container
        self.container = ctk.CTkFrame(self)
        self.container.pack(fill="both", expand=True)
        
        # Show appropriate frame
        self.show_login()
    
    def center_window(self):
        """Center window on screen"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def show_login(self):
        """Show login frame"""
        for widget in self.container.winfo_children():
            widget.destroy()
        
        self.login_frame = LoginFrame(self.container, self)
        self.login_frame.pack(fill="both", expand=True)
    
    def show_main_app(self):
        """Show main application"""
        for widget in self.container.winfo_children():
            widget.destroy()
        
        self.main_app = MainApp(self.container, self)
        self.main_app.pack(fill="both", expand=True)
    
    def logout(self):
        """Logout and return to login screen"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.show_login()

def main():
    app = App()
    app.mainloop()

if __name__ == "__main__":
    main()