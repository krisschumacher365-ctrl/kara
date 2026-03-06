"""
K.A.R. & Athena Holdings - Business Management System
Greek Pantheon Design Aesthetic
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import os
import csv
import json
import shutil
import winsound
from datetime import datetime
from pathlib import Path
import markdown
from PIL import Image, ImageTk, ImageDraw
import random
import math


class BusinessApp:
    def __init__(self, root):
        self.root = root
        self.root.title("K.A.R. & Athena Holdings")
        self.root.geometry("1200x800")
        
        # Greek Pantheon Color Scheme - Glossy Dark Marble
        self.colors = {
            'marble': '#F5F5DC',
            'cream': '#FFFFF0',
            'navy': '#0f1419',  # Deeper navy, almost black
            'midnight': '#16213e',
            'gold': '#D4AF37',
            'bronze': '#CD7F32',
            'olive_green': '#2E7D32',
            'warning_gold': '#F9A825',
            'urgent_red': '#C62828',
            'bg': '#1a1a1a',  # Darker glossy background
            'content_bg': '#252525',  # Subtle lift from background
            'card_bg': '#2d2d2d',  # Glossy card surface
            'card_highlight': '#3a3a3a',  # Highlighted card edge
            'text_light': '#f0f0f0',  # Brighter text for contrast
            'text_dark': '#888888',  # Muted text
            'border': '#D4AF37',
            'border_subtle': '#4a4a4a',  # Subtle borders for depth
            'sidebar_bg': '#0d1117',  # Deep glossy sidebar
            'glossy_accent': '#ffffff'  # For subtle highlights/gloss effects
        }
        
        # Set base directory
        self.base_dir = Path(__file__).parent.parent
        
        # Load portfolio tab names
        self.load_portfolio_names()
        
        # Load tasks
        self.tasks = self.load_tasks()
        self.task_filter = tk.StringVar(value="All")
        
        # Load contacts
        self.contacts = self.load_contacts()
        self.contact_filter = tk.StringVar(value="All")
        self.contact_search_var = tk.StringVar()
        
        # Load documents
        self.documents = self.load_documents()
        self.document_filter = tk.StringVar(value="All")
        self.document_search_var = tk.StringVar()
        
        # Load transactions
        self.transactions = self.load_transactions()
        self.transaction_filter = tk.StringVar(value="All")
        self.transaction_category_filter = tk.StringVar(value="All")
        
        # Load tracked goals
        self.tracked_goals = self.load_tracked_goals()
        self.goal_status_filter = tk.StringVar(value="All")
        
        # Load meetings
        self.meetings = self.load_meetings()
        self.current_calendar_date = datetime.now()

        
        # Configure root window
        self.root.configure(bg=self.colors['bg'])
        
        # Create marble background texture
        self.create_marble_background()
        
        # Track current section and save context
        self.current_section = 'home'
        self.save_context = {}
        
        # Create menu bar
        self.create_menu_bar()
        
        # Create status bar at bottom (before other elements)
        self.create_status_bar()
        
        # Create main layout with sidebar
        self.create_sidebar()
        
        # Main container for content
        self.main_container = tk.Frame(self.root, bg=self.colors['bg'])
        self.main_container.pack(side='right', fill='both', expand=True)
        
        # Set up keyboard shortcuts
        self.setup_keyboard_shortcuts()
        
        # Set up close handler for auto-backup
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Play startup sound
        self.play_startup_sound()
        
        # Show home screen by default
        self.show_home()
    
    def play_startup_sound(self):
        """Play the harp startup sound"""
        try:
            sound_file = Path("sounds/harp_startup.wav")
            if sound_file.exists():
                winsound.PlaySound(str(sound_file), winsound.SND_FILENAME | winsound.SND_ASYNC)
        except Exception as e:
            # Silently fail if sound doesn't play - don't interrupt startup
            pass
    
    def setup_keyboard_shortcuts(self):
        """Set up global keyboard shortcuts for navigation and actions"""
        # Navigation shortcuts
        self.root.bind('<Control-Key-1>', lambda e: self.show_home())
        self.root.bind('<Control-Key-2>', lambda e: self.show_tasks())
        self.root.bind('<Control-Key-3>', lambda e: self.show_contacts())
        self.root.bind('<Control-Key-4>', lambda e: self.show_portfolio())
        self.root.bind('<Control-Key-5>', lambda e: self.show_financial())
        self.root.bind('<Control-Key-6>', lambda e: self.show_corporate())
        self.root.bind('<Control-Key-7>', lambda e: self.show_operations())
        self.root.bind('<Control-Key-8>', lambda e: self.show_calendar())
        self.root.bind('<Control-Key-9>', lambda e: self.show_backup())
        
        # Save shortcut - saves current section
        self.root.bind('<Control-s>', lambda e: self.save_current_section())
        self.root.bind('<Control-S>', lambda e: self.save_current_section())
    
    def save_current_section(self):
        """Save data based on current section"""
        if self.current_section == 'financial':
            self.save_week_data()
        elif self.current_section == 'portfolio':
            # Save all portfolio tabs
            if hasattr(self, 'save_context') and 'portfolio_widgets' in self.save_context:
                for project_num, text_widget in self.save_context['portfolio_widgets'].items():
                    self.auto_save_portfolio(project_num, text_widget)
                print("✓ Saved all portfolio projects")
        else:
            print(f"No save action for {self.current_section}")
    
    def create_status_bar(self):
        """Create status bar with keyboard shortcut hints"""
        status_bar = tk.Frame(self.root, bg=self.colors['navy'], height=25)
        status_bar.pack(side='bottom', fill='x')
        
        shortcuts_text = "Shortcuts: Ctrl+1=Dashboard | Ctrl+2=Tasks | Ctrl+3=Contacts | Ctrl+4=Portfolio | Ctrl+5=Financial | Ctrl+6=Corporate | Ctrl+7=Operations | Ctrl+8=Calendar | Ctrl+9=Backup | Ctrl+S=Save"
        
        tk.Label(
            status_bar,
            text=shortcuts_text,
            font=('Georgia', 9),
            bg=self.colors['navy'],
            fg=self.colors['text_dark'],
            padx=10,
            pady=3
        ).pack(side='left')
    
    def clear_screen(self):
        """Clear all widgets from main container"""
        for widget in self.main_container.winfo_children():
            widget.destroy()
    
    def add_text_context_menu(self, text_widget):
        """Add right-click context menu with copy/paste to text widget"""
        context_menu = tk.Menu(text_widget, tearoff=0, 
                              bg=self.colors['card_bg'], 
                              fg=self.colors['text_light'], 
                              activebackground=self.colors['gold'],
                              activeforeground=self.colors['navy'])
        
        context_menu.add_command(label="Cut", accelerator="Ctrl+X",
                                command=lambda: text_widget.event_generate("<<Cut>>"))
        context_menu.add_command(label="Copy", accelerator="Ctrl+C",
                                command=lambda: text_widget.event_generate("<<Copy>>"))
        context_menu.add_command(label="Paste", accelerator="Ctrl+V",
                                command=lambda: text_widget.event_generate("<<Paste>>"))
        context_menu.add_separator()
        context_menu.add_command(label="Select All", accelerator="Ctrl+A",
                                command=lambda: text_widget.tag_add("sel", "1.0", "end"))
        
        def show_context_menu(event):
            try:
                context_menu.tk_popup(event.x_root, event.y_root)
            finally:
                context_menu.grab_release()
        
        text_widget.bind("<Button-3>", show_context_menu)
        
        # Also bind Ctrl+A for select all (it's not default in Tkinter)
        text_widget.bind("<Control-a>", lambda e: text_widget.tag_add("sel", "1.0", "end"))
        text_widget.bind("<Control-A>", lambda e: text_widget.tag_add("sel", "1.0", "end"))
    
    def add_entry_context_menu(self, entry_widget):
        """Add right-click context menu with copy/paste to Entry widget"""
        context_menu = tk.Menu(entry_widget, tearoff=0, 
                              bg=self.colors['card_bg'], 
                              fg=self.colors['text_light'], 
                              activebackground=self.colors['gold'],
                              activeforeground=self.colors['navy'])
        
        context_menu.add_command(label="Cut", accelerator="Ctrl+X",
                                command=lambda: entry_widget.event_generate("<<Cut>>"))
        context_menu.add_command(label="Copy", accelerator="Ctrl+C",
                                command=lambda: entry_widget.event_generate("<<Copy>>"))
        context_menu.add_command(label="Paste", accelerator="Ctrl+V",
                                command=lambda: entry_widget.event_generate("<<Paste>>"))
        context_menu.add_separator()
        context_menu.add_command(label="Select All", accelerator="Ctrl+A",
                                command=lambda: entry_widget.select_range(0, tk.END))
        
        def show_context_menu(event):
            try:
                context_menu.tk_popup(event.x_root, event.y_root)
            finally:
                context_menu.grab_release()
        
        entry_widget.bind("<Button-3>", show_context_menu)
        
        # Also bind Ctrl+A for select all
        entry_widget.bind("<Control-a>", lambda e: entry_widget.select_range(0, tk.END))
        entry_widget.bind("<Control-A>", lambda e: entry_widget.select_range(0, tk.END))
    
    def create_marble_background(self):
        """Create dark marble texture with gold veins"""
        width, height = 400, 400  # Tile size
        
        # Create base dark marble image
        img = Image.new('RGB', (width, height), (20, 20, 20))
        draw = ImageDraw.Draw(img, 'RGBA')
        
        # Add subtle noise to base
        pixels = img.load()
        for y in range(height):
            for x in range(width):
                noise = random.randint(-8, 8)
                base = 20 + noise
                pixels[x, y] = (base, base, base)
        
        # Draw gold marble veins
        num_veins = 8
        for _ in range(num_veins):
            start_x = random.randint(-width//2, width)
            start_y = random.randint(-height//2, height)
            
            points = []
            x, y = start_x, start_y
            angle = random.uniform(0, 2 * math.pi)
            
            for step in range(random.randint(50, 100)):
                x += math.cos(angle) * random.randint(6, 12)
                y += math.sin(angle) * random.randint(6, 12)
                angle += random.uniform(-0.25, 0.25)
                points.append((int(x), int(y)))
            
            if len(points) > 1:
                # Gold veins
                vein_alpha = random.randint(25, 50)
                vein_color = (212, 175, 55, vein_alpha)
                draw.line(points, fill=vein_color, width=random.randint(1, 2))
                
                # Glow effect
                glow_color = (212, 175, 55, vein_alpha // 3)
                draw.line(points, fill=glow_color, width=random.randint(3, 5))
        
        # Save texture
        marble_path = self.base_dir / 'app' / 'marble_bg.png'
        img.save(marble_path)
        
        # Store for later use (can be tiled as background)
        self.marble_texture = img
    
    def create_menu_bar(self):
        """Create top menu bar"""
        menubar = tk.Menu(self.root, bg=self.colors['navy'], fg=self.colors['gold'], 
                         activebackground=self.colors['gold'], activeforeground=self.colors['navy'])
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0, bg=self.colors['card_bg'], 
                           fg=self.colors['text_light'], activebackground=self.colors['gold'])
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Save (Ctrl+S)", command=self.universal_save, accelerator="Ctrl+S")
        file_menu.add_command(label="Print (Ctrl+P)", command=self.print_current_section, accelerator="Ctrl+P")
        file_menu.add_separator()
        file_menu.add_command(label="Create Backup", command=self.create_backup)
        file_menu.add_command(label="Backup Manager (Ctrl+9)", command=self.show_backup, accelerator="Ctrl+9")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Bind keyboard shortcuts
        self.root.bind('<Control-s>', lambda e: self.universal_save())
        self.root.bind('<Control-p>', lambda e: self.print_current_section())
        self.root.bind('<Control-P>', lambda e: self.print_current_section())
    
    def universal_save(self):
        """Smart save based on current section"""
        if self.current_section == 'financial':
            self.save_financial_data()
        elif self.current_section == 'portfolio':
            self.save_all_portfolio_tabs()
        elif self.current_section in ['corporate', 'operations']:
            self.save_current_markdown()
        else:
            messagebox.showinfo("Save", "Nothing to save in this section")
    
    def save_all_portfolio_tabs(self):
        """Save all portfolio project tabs"""
        if 'portfolio_widgets' in self.save_context:
            saved = 0
            for project_num, text_widget in self.save_context['portfolio_widgets'].items():
                try:
                    content = text_widget.get('1.0', 'end-1c')
                    project_file = self.base_dir / "portfolio" / f"project-{project_num}.md"
                    with open(project_file, 'w', encoding='utf-8') as f:
                        f.write(content)
                    saved += 1
                except Exception as e:
                    print(f"Error saving project {project_num}: {e}")
            
            if saved > 0:
                messagebox.showinfo("Success", f"Saved {saved} project(s)!")
        else:
            messagebox.showwarning("Save", "No portfolio data to save")
    
    def save_current_markdown(self):
        """Save current markdown document"""
        if 'markdown_widget' in self.save_context and 'markdown_path' in self.save_context:
            try:
                content = self.save_context['markdown_widget'].get('1.0', 'end-1c')
                with open(self.save_context['markdown_path'], 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo("Success", "Document saved!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save: {e}")
        else:
            messagebox.showwarning("Save", "No document to save")
    
    def create_sidebar(self):
        """Create left sidebar with logo and navigation"""
        sidebar = tk.Frame(self.root, bg=self.colors['sidebar_bg'], width=250)
        sidebar.pack(side='left', fill='y')
        sidebar.pack_propagate(False)
        
        # Add marble background using Canvas
        sidebar_canvas = tk.Canvas(sidebar, width=250, height=1200, bg='#0d1117', highlightthickness=0)
        sidebar_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        
        # Tile marble texture vertically
        if hasattr(self, 'marble_texture'):
            tile_height = 1200
            tiled = Image.new('RGB', (250, tile_height), (13, 17, 23))
            for y in range(0, tile_height, 400):
                remaining_height = min(400, tile_height - y)
                tiled.paste(self.marble_texture.crop((0, 0, 250, remaining_height)), (0, y))
            
            marble_photo = ImageTk.PhotoImage(tiled)
            sidebar_canvas.create_image(0, 0, image=marble_photo, anchor='nw')
            sidebar_canvas.marble_photo = marble_photo  # Keep reference
        
        # Logo area - render directly on canvas instead
        try:
            logo_path = self.base_dir / 'app' / 'logo.png'
            if logo_path.exists():
                # Load image
                img = Image.open(logo_path)
                # Resize to fit sidebar (max 180x180)
                img.thumbnail((180, 180), Image.Resampling.LANCZOS)
                logo_photo = ImageTk.PhotoImage(img)
                
                # Display on canvas
                sidebar_canvas.create_image(125, 150, image=logo_photo, anchor='center')
                sidebar_canvas.logo_photo = logo_photo  # Keep a reference
            else:
                # Fallback to text logo on canvas
                sidebar_canvas.create_text(125, 150, text="K.A.R. &\nATHENA", 
                                          font=('Trajan Pro', 16, 'bold'), 
                                          fill=self.colors['gold'], justify='center')
        except Exception as e:
            # Fallback to text logo on canvas
            sidebar_canvas.create_text(125, 150, text="K.A.R. &\nATHENA", 
                                      font=('Trajan Pro', 16, 'bold'), 
                                      fill=self.colors['gold'], justify='center')
        
        # Divider line on canvas
        sidebar_canvas.create_line(20, 280, 230, 280, fill=self.colors['gold'], width=2)
        
        # Navigation buttons - render as text directly on canvas
        nav_buttons = [
            ("📊 Dashboard", self.show_dashboard),
            ("📋 Tasks", self.show_tasks),
            ("👥 Contacts", self.show_contacts),
            ("🏢 Corporate", self.show_corporate),
            ("📁 Portfolio", self.show_portfolio),
            ("💰 Financial", self.show_financial),
            ("⚙️ Operations", self.show_operations),
            ("📅 Calendar", self.show_calendar),
            ("💾 Backup", self.show_backup)
        ]
        
        button_y = 320
        self.nav_text_ids = []
        for text, command in nav_buttons:
            # Create text on canvas
            text_id = sidebar_canvas.create_text(
                20, button_y + 15,
                text=text,
                font=('Georgia', 12, 'bold'),
                fill=self.colors['cream'],
                anchor='w'
            )
            self.nav_text_ids.append(text_id)
            
            # Bind click event to the text
            sidebar_canvas.tag_bind(text_id, '<Button-1>', lambda e, cmd=command: cmd())
            
            # Hover effects
            def on_enter(e, tid=text_id):
                sidebar_canvas.itemconfig(tid, fill=self.colors['gold'])
                sidebar_canvas.config(cursor='hand2')
            
            def on_leave(e, tid=text_id):
                sidebar_canvas.itemconfig(tid, fill=self.colors['cream'])
                sidebar_canvas.config(cursor='')
            
            sidebar_canvas.tag_bind(text_id, '<Enter>', on_enter)
            sidebar_canvas.tag_bind(text_id, '<Leave>', on_leave)
            
            button_y += 55
        
        # Capital display at bottom on canvas
        capital = self.get_current_capital()
        sidebar_canvas.create_text(125, 1150, text=f"💰 ${capital:,.0f}", 
                                  font=('Georgia', 12, 'bold'), 
                                  fill=self.colors['gold'], anchor='center')
        
        # Date display on canvas
        sidebar_canvas.create_text(125, 1180, 
                                  text=datetime.now().strftime('%b %d, %Y'),
                                  font=('Georgia', 9), 
                                  fill=self.colors['cream'], anchor='center')
    
    def create_text_logo(self, parent):
        """Create text-based logo as fallback"""
        logo_border = tk.Frame(parent, bg=self.colors['gold'], padx=2, pady=2)
        logo_border.pack(padx=20, pady=10)
        
        logo_inner = tk.Frame(logo_border, bg=self.colors['sidebar_bg'], padx=20, pady=15)
        logo_inner.pack()
        
        logo_text = tk.Label(
            logo_inner,
            text="K.A.R. &\nATHENA",
            font=('Trajan Pro', 14, 'bold'),
            bg=self.colors['sidebar_bg'],
            fg=self.colors['gold'],
            justify='center'
        )
        logo_text.pack()
    
    def create_header(self, title, show_back=False):
        """Create consistent header across all screens"""
        header_frame = tk.Frame(self.main_container, bg=self.colors['navy'], height=80)
        header_frame.pack(fill='x', pady=(0, 2))
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text=title,
            font=('Trajan Pro', 24, 'bold'),
            bg=self.colors['navy'],
            fg=self.colors['gold']
        )
        title_label.pack(side='left', padx=30, pady=15)
        
        # Divider line
        divider = tk.Frame(self.main_container, bg=self.colors['gold'], height=3)
        divider.pack(fill='x')
    
    def create_icon_button(self, parent, text, icon, command, row, col):
        """Create large icon button for home screen - DEPRECATED"""
        pass
    
    def show_dashboard(self):
        """Display main dashboard"""
        self.clear_screen()
        self.current_section = 'dashboard'
        self.create_header("📊 DASHBOARD")
        
        # Scrollable content
        canvas = tk.Canvas(self.main_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        # Create window with width=full canvas width
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=canvas.winfo_reqwidth())
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Bind to resize event to keep full width
        def on_canvas_configure(event):
            canvas.itemconfig(1, width=event.width)
        canvas.bind('<Configure>', on_canvas_configure)
        
        # Enable mouse wheel scrolling - use bind instead of bind_all to avoid stale references
        def on_mousewheel(event):
            try:
                if canvas.winfo_exists():
                    canvas.yview_scroll(int(-1*(event.delta/120)), "units")
            except:
                pass
        
        # Bind to the canvas and frame, not globally
        canvas.bind("<MouseWheel>", on_mousewheel)
        scrollable_frame.bind("<MouseWheel>", on_mousewheel)
        
        # Bind Enter/Leave to enable scrolling when mouse is over the canvas
        def bind_scroll(event):
            canvas.bind_all("<MouseWheel>", on_mousewheel)
        def unbind_scroll(event):
            canvas.unbind_all("<MouseWheel>")
        
        canvas.bind("<Enter>", bind_scroll)
        canvas.bind("<Leave>", unbind_scroll)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Configure grid to expand
        scrollable_frame.grid_columnconfigure(0, weight=1)
        
        # Dashboard content
        self.create_mission_section(scrollable_frame, 0)
        self.create_financial_quick_view(scrollable_frame, 1)
        self.create_goals_section(scrollable_frame, 2)
        self.create_ventures_section(scrollable_frame, 3)
        self.create_financial_snapshot(scrollable_frame, 4)
    
    def create_mission_section(self, parent, row):
        """Create mission statement section with marble background"""
        # Full-width section
        section = tk.Frame(parent, bg=self.colors['bg'])
        section.grid(row=row, column=0, pady=(20, 40), padx=0, sticky='ew')
        section.grid_columnconfigure(0, weight=1)
        
        # Use Canvas instead for proper marble background
        mission_canvas = tk.Canvas(section, height=300, bg='#0d1117', highlightthickness=0)
        mission_canvas.pack(fill='x', padx=100)
        
        # Add marble background as canvas image
        if hasattr(self, 'marble_texture'):
            # Create wide tiled version
            tiled_width = 1400
            tiled = Image.new('RGB', (tiled_width, 300), (13, 17, 23))
            for x in range(0, tiled_width, 400):
                for y in range(0, 300, 400):
                    tiled.paste(self.marble_texture.crop((0, 0, min(400, tiled_width-x), min(400, 300-y))), (x, y))
            
            marble_photo = ImageTk.PhotoImage(tiled)
            self.mission_marble_bg = mission_canvas.create_image(0, 0, image=marble_photo, anchor='nw')
            mission_canvas.marble_photo = marble_photo  # Keep reference
        
        # Mission statement directly on canvas - will be repositioned on resize
        self.mission_text = mission_canvas.create_text(
            0, 100,
            text='"We turn wisdom into action and action into legacy"',
            font=('Georgia', 18, 'italic'),
            fill=self.colors['text_light'],
            width=900,
            anchor='center'
        )
        
        # Values
        values = ["Learn.Grow.Evolve", "Integrity Over Everything", "Take Action"]
        self.mission_values = []
        for i, value in enumerate(values):
            text_id = mission_canvas.create_text(
                0, 160 + (i * 35),
                text=f"• {value}",
                font=('Georgia', 14, 'bold'),
                fill=self.colors['gold'],
                anchor='center'
            )
            self.mission_values.append(text_id)
        
        # Bind resize to reposition text
        def reposition_mission_text(event):
            center_x = event.width // 2
            mission_canvas.coords(self.mission_text, center_x, 100)
            for text_id in self.mission_values:
                current_coords = mission_canvas.coords(text_id)
                mission_canvas.coords(text_id, center_x, current_coords[1])
        
        mission_canvas.bind('<Configure>', reposition_mission_text)
    
    def create_financial_quick_view(self, parent, row):
        """Create collapsible financial quick view widget"""
        # Full-width section
        section = tk.Frame(parent, bg=self.colors['bg'])
        section.grid(row=row, column=0, pady=(0, 30), padx=0, sticky='ew')
        section.grid_columnconfigure(0, weight=1)
        
        # Content area
        content = tk.Frame(section, bg=self.colors['bg'])
        content.pack(fill='x', padx=100)
        
        # Widget container with border
        widget_frame = tk.Frame(content, bg=self.colors['card_bg'], relief='solid', borderwidth=2)
        widget_frame.pack(fill='x')
        
        # Header (clickable to expand/collapse)
        header_frame = tk.Frame(widget_frame, bg=self.colors['navy'], cursor='hand2')
        header_frame.pack(fill='x')
        
        # Store expanded state
        self.financial_quick_expanded = tk.BooleanVar(value=True)
        
        # Toggle function
        def toggle_details():
            if self.financial_quick_expanded.get():
                details_frame.pack_forget()
                expand_label.config(text="▼")
                self.financial_quick_expanded.set(False)
            else:
                details_frame.pack(fill='x', padx=20, pady=10)
                expand_label.config(text="▲")
                self.financial_quick_expanded.set(True)
        
        header_frame.bind('<Button-1>', lambda e: toggle_details())
        
        # Header content
        tk.Label(
            header_frame,
            text="💵 FINANCIAL QUICK VIEW",
            font=('Georgia', 16, 'bold'),
            bg=self.colors['navy'],
            fg=self.colors['gold']
        ).pack(side='left', padx=20, pady=12)
        
        expand_label = tk.Label(
            header_frame,
            text="▲",
            font=('Georgia', 14, 'bold'),
            bg=self.colors['navy'],
            fg=self.colors['gold'],
            cursor='hand2'
        )
        expand_label.pack(side='right', padx=20)
        expand_label.bind('<Button-1>', lambda e: toggle_details())
        
        # Load financial data
        weekly_data = self.load_financial_spreadsheet()
        current_week = str(datetime.now().isocalendar()[1])
        
        # Calculate this week's data
        this_week_net = 0
        if current_week in weekly_data:
            week_data = weekly_data[current_week]
            revenue = sum(float(week_data.get(k, 0) or 0) for k in week_data if k.startswith('revenue_'))
            expenses = sum(float(week_data.get(k, 0) or 0) for k in week_data if k.startswith('expenses_'))
            taxes = sum(float(week_data.get(k, 0) or 0) for k in week_data if k.startswith('taxes_'))
            this_week_net = revenue - expenses - taxes
        
        # Calculate last week's data
        last_week = str(int(current_week) - 1) if int(current_week) > 1 else "52"
        last_week_net = 0
        if last_week in weekly_data:
            week_data = weekly_data[last_week]
            revenue = sum(float(week_data.get(k, 0) or 0) for k in week_data if k.startswith('revenue_'))
            expenses = sum(float(week_data.get(k, 0) or 0) for k in week_data if k.startswith('expenses_'))
            taxes = sum(float(week_data.get(k, 0) or 0) for k in week_data if k.startswith('taxes_'))
            last_week_net = revenue - expenses - taxes
        
        # Calculate trend
        if last_week_net != 0:
            trend_percent = ((this_week_net - last_week_net) / abs(last_week_net)) * 100
        else:
            trend_percent = 0
        
        trend_arrow = "↑" if this_week_net > last_week_net else "↓" if this_week_net < last_week_net else "→"
        trend_color = self.colors['olive_green'] if this_week_net >= last_week_net else self.colors['urgent_red']
        
        # Current capital
        current_capital = self.get_current_capital()
        
        # Calculate capital trend (vs starting)
        starting_capital = 1000.00
        capital_change = current_capital - starting_capital
        capital_arrow = "↑" if capital_change > 0 else "↓" if capital_change < 0 else "→"
        capital_color = self.colors['olive_green'] if capital_change >= 0 else self.colors['urgent_red']
        
        # Details frame (collapsible)
        details_frame = tk.Frame(widget_frame, bg=self.colors['card_bg'])
        details_frame.pack(fill='x', padx=20, pady=10)
        
        # This week's net
        week_row = tk.Frame(details_frame, bg=self.colors['card_bg'])
        week_row.pack(fill='x', pady=8)
        
        tk.Label(
            week_row,
            text=f"This Week (Week {current_week}) Net Profit:",
            font=('Georgia', 13, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light']
        ).pack(side='left')
        
        tk.Label(
            week_row,
            text=f"  {trend_arrow} ${this_week_net:,.2f}",
            font=('Georgia', 13, 'bold'),
            bg=self.colors['card_bg'],
            fg=trend_color
        ).pack(side='left', padx=10)
        
        if trend_percent != 0:
            tk.Label(
                week_row,
                text=f"({trend_percent:+.1f}% vs last week)",
                font=('Georgia', 11),
                bg=self.colors['card_bg'],
                fg=self.colors['text_dark']
            ).pack(side='left')
        
        # Current capital
        capital_row = tk.Frame(details_frame, bg=self.colors['card_bg'])
        capital_row.pack(fill='x', pady=8)
        
        tk.Label(
            capital_row,
            text="Current Capital:",
            font=('Georgia', 13, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light']
        ).pack(side='left')
        
        tk.Label(
            capital_row,
            text=f"  {capital_arrow} ${current_capital:,.2f}",
            font=('Georgia', 13, 'bold'),
            bg=self.colors['card_bg'],
            fg=capital_color
        ).pack(side='left', padx=10)
        
        tk.Label(
            capital_row,
            text=f"({capital_change:+,.2f} from start)",
            font=('Georgia', 11),
            bg=self.colors['card_bg'],
            fg=self.colors['text_dark']
        ).pack(side='left')
        
        # Quick action button
        action_row = tk.Frame(details_frame, bg=self.colors['card_bg'])
        action_row.pack(fill='x', pady=(10, 5))
        
        tk.Button(
            action_row,
            text="📊 Go to Financial Details",
            font=('Georgia', 11),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=15,
            pady=5,
            cursor='hand2',
            command=self.show_financial
        ).pack(side='left')
    
    def create_goals_section(self, parent, row):
        """Create strategic goals section - editable and auto-saving"""
        # Full-width section
        section = tk.Frame(parent, bg=self.colors['bg'])
        section.grid(row=row, column=0, pady=40, padx=0, sticky='ew')
        section.grid_columnconfigure(0, weight=1)
        
        # Content area - no box, just content
        content = tk.Frame(section, bg=self.colors['bg'])
        content.pack(fill='x', padx=100)
        
        # Header with edit button
        header_frame = tk.Frame(content, bg=self.colors['bg'])
        header_frame.pack(fill='x', pady=(0, 25))
        
        tk.Label(
            header_frame,
            text="🎲 STRATEGIC GOALS (Year 1)",
            font=('Georgia', 18, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(side='left')
        
        tk.Button(
            header_frame,
            text="✏️ Edit Goals",
            font=('Georgia', 11),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=15,
            pady=5,
            cursor='hand2',
            command=self.edit_goals
        ).pack(side='right')
        
        # Load goals data
        goals_data = self.load_goals_data()
        
        for goal_key in ['capital_target', 'risk_limit', 'current_capital', 'focus', 'priority']:
            goal = goals_data.get(goal_key, {})
            
            # Goal row with generous spacing
            goal_row = tk.Frame(content, bg=self.colors['bg'])
            goal_row.pack(fill='x', pady=10)
            
            tk.Label(
                goal_row,
                text=f"{goal.get('icon', '💡')} {goal.get('label', 'Goal')}:",
                font=('Georgia', 14, 'bold'),
                bg=self.colors['bg'],
                fg=self.colors['gold']
            ).pack(side='left', padx=(0, 15))
            
            # Determine color
            color_map = {
                'gold': self.colors['gold'],
                'red': self.colors['urgent_red'],
                'yellow': self.colors['warning_gold'],
                'light': self.colors['text_light'],
                'green': self.colors['olive_green']
            }
            color = color_map.get(goal.get('color', 'light'), self.colors['text_light'])
            
            tk.Label(
                goal_row,
                text=goal.get('description', ''),
                font=('Georgia', 14),
                bg=self.colors['bg'],
                fg=color
            ).pack(side='left')
    
    def create_ventures_section(self, parent, row):
        """Create current ventures section - editable and auto-saving"""
        # Full-width section
        section = tk.Frame(parent, bg=self.colors['bg'])
        section.grid(row=row, column=0, pady=40, padx=0, sticky='ew')
        section.grid_columnconfigure(0, weight=1)
        
        # Content area
        content = tk.Frame(section, bg=self.colors['bg'])
        content.pack(fill='x', padx=100)
        
        # Header with edit button
        header_frame = tk.Frame(content, bg=self.colors['bg'])
        header_frame.pack(fill='x', pady=(0, 25))
        
        tk.Label(
            header_frame,
            text="🚀 CURRENT VENTURES & OPPORTUNITIES",
            font=('Georgia', 18, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(side='left')
        
        tk.Button(
            header_frame,
            text="✏️ Edit Ventures",
            font=('Georgia', 11),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=15,
            pady=5,
            cursor='hand2',
            command=self.edit_ventures
        ).pack(side='right')
        
        # Load venture data
        venture_data = self.load_venture_data()
        
        # Active opportunity with subtle card
        venture_card = tk.Frame(content, bg=self.colors['card_bg'])
        venture_card.pack(fill='x', pady=(0, 20))
        
        venture_inner = tk.Frame(venture_card, bg=self.colors['card_bg'])
        venture_inner.pack(fill='both', expand=True, padx=30, pady=25)
        
        venture_title = tk.Label(
            venture_inner,
            text=f"📦 {venture_data.get('title', 'No venture set')}",
            font=('Georgia', 16, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light']
        )
        venture_title.pack(anchor='w', pady=(0, 15))
        
        details = [
            ("Status", venture_data.get('status', 'Not set'), self.colors['warning_gold']),
            ("Target", venture_data.get('target', 'Not set'), self.colors['text_light']),
            ("Category", venture_data.get('category', 'Not set'), self.colors['text_light']),
            ("Next Step", venture_data.get('next_step', 'Not set'), self.colors['olive_green'])
        ]
        
        for label, value, color in details:
            detail_row = tk.Frame(venture_inner, bg=self.colors['card_bg'])
            detail_row.pack(fill='x', pady=6)
            
            tk.Label(
                detail_row,
                text=f"{label}:",
                font=('Georgia', 13, 'bold'),
                bg=self.colors['card_bg'],
                fg=self.colors['gold']
            ).pack(side='left', padx=(0, 12))
            
            tk.Label(
                detail_row,
                text=value,
                font=('Georgia', 13),
                bg=self.colors['card_bg'],
                fg=color
            ).pack(side='left')
        
        # Future opportunities
        future = tk.Label(
            content,
            text=venture_data.get('future', '💡 Additional opportunities being researched...'),
            font=('Georgia', 13, 'italic'),
            bg=self.colors['bg'],
            fg=self.colors['text_dark']
        )
        future.pack(anchor='w', pady=(10, 0))
    
    def load_venture_data(self):
        """Load venture data from JSON"""
        venture_file = self.base_dir / 'ventures' / 'current_venture.json'
        
        # Default data
        default_data = {
            'title': 'Food Transport to Truckers',
            'status': 'Under Evaluation',
            'target': 'Delivery to remote worksites',
            'category': 'Food Industry • Personal Services',
            'next_step': 'Complete market research & pricing analysis',
            'future': '💡 Additional opportunities being researched...'
        }
        
        if venture_file.exists():
            try:
                with open(venture_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return default_data
        return default_data
    
    def save_venture_data(self, data):
        """Save venture data to JSON"""
        venture_file = self.base_dir / 'ventures' / 'current_venture.json'
        venture_file.parent.mkdir(exist_ok=True)
        
        with open(venture_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        
        print("✓ Saved venture data")
    
    def edit_ventures(self):
        """Open dialog to edit venture details"""
        # Create popup dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Current Venture")
        dialog.geometry("600x600")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Load current data
        venture_data = self.load_venture_data()
        
        # Title
        tk.Label(
            dialog,
            text="Edit Current Venture & Opportunities",
            font=('Georgia', 16, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(pady=20)
        
        # Container for scrollable content
        content_container = tk.Frame(dialog, bg=self.colors['bg'])
        content_container.pack(fill='both', expand=True)
        
        # Scrollable frame
        canvas = tk.Canvas(content_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(content_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        
        canvas.pack(side="left", fill="both", expand=True, padx=(30, 0))
        scrollbar.pack(side="right", fill="y", padx=(0, 30))
        
        # Form frame
        form_frame = tk.Frame(scrollable_frame, bg=self.colors['bg'])
        form_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Fields
        fields = {}
        field_configs = [
            ('title', 'Venture Title:', 1),
            ('status', 'Status:', 1),
            ('target', 'Target Market:', 1),
            ('category', 'Category:', 1),
            ('next_step', 'Next Step:', 2),
            ('future', 'Future Opportunities:', 3)
        ]
        
        for field_key, label_text, height in field_configs:
            tk.Label(
                form_frame,
                text=label_text,
                font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'],
                fg=self.colors['text_light']
            ).pack(anchor='w', pady=(10, 5))
            
            if height == 1:
                entry = tk.Entry(
                    form_frame,
                    font=('Georgia', 11),
                    bg=self.colors['content_bg'],
                    fg=self.colors['text_light'],
                    insertbackground=self.colors['gold'],
                    relief='solid',
                    borderwidth=1
                )
                entry.insert(0, venture_data.get(field_key, ''))
                entry.pack(fill='x', pady=(0, 5))
                self.add_entry_context_menu(entry)
                fields[field_key] = entry
            else:
                text_widget = tk.Text(
                    form_frame,
                    font=('Georgia', 11),
                    bg=self.colors['content_bg'],
                    fg=self.colors['text_light'],
                    insertbackground=self.colors['gold'],
                    relief='solid',
                    borderwidth=1,
                    height=height,
                    wrap=tk.WORD
                )
                text_widget.insert('1.0', venture_data.get(field_key, ''))
                text_widget.pack(fill='x', pady=(0, 5))
                self.add_text_context_menu(text_widget)
                fields[field_key] = text_widget
        
        # Save function
        def save_and_close():
            new_data = {}
            for key, widget in fields.items():
                if isinstance(widget, tk.Entry):
                    new_data[key] = widget.get()
                else:
                    new_data[key] = widget.get('1.0', 'end-1c')
            
            self.save_venture_data(new_data)
            dialog.destroy()
            
            # Refresh dashboard to show updated data
            if self.current_section == 'dashboard':
                self.show_dashboard()
            
            messagebox.showinfo("Success", "Venture details updated! Refresh dashboard to see changes.")
        
        # Buttons
        btn_frame = tk.Frame(dialog, bg=self.colors['bg'])
        btn_frame.pack(pady=20)
        
        tk.Button(
            btn_frame,
            text="💾 Save & Close",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=save_and_close
        ).pack(side='left', padx=5)
        
        tk.Button(
            btn_frame,
            text="Cancel",
            font=('Georgia', 11),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=dialog.destroy
        ).pack(side='left', padx=5)
    
    def load_goals_data(self):
        """Load strategic goals data from JSON"""
        goals_file = self.base_dir / 'goals' / 'strategic_goals.json'
        
        # Default data
        default_data = {
            'capital_target': {
                'icon': '💰',
                'label': 'Capital Target',
                'description': '$20,000 by end of Year 1',
                'color': 'gold'
            },
            'risk_limit': {
                'icon': '🛡️',
                'label': 'Risk Limit',
                'description': 'Maximum acceptable loss: $20,000',
                'color': 'red'
            },
            'current_capital': {
                'icon': '📊',
                'label': 'Current Capital',
                'description': '$1,000',
                'color': 'yellow'
            },
            'focus': {
                'icon': '🎯',
                'label': 'Focus',
                'description': 'Food industry & personal services opportunities',
                'color': 'light'
            },
            'priority': {
                'icon': '🚀',
                'label': 'Priority',
                'description': 'Launch first income-generating venture',
                'color': 'green'
            }
        }
        
        if goals_file.exists():
            try:
                with open(goals_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return default_data
        return default_data
    
    def save_goals_data(self, data):
        """Save strategic goals data to JSON"""
        goals_file = self.base_dir / 'goals' / 'strategic_goals.json'
        goals_file.parent.mkdir(exist_ok=True)
        
        with open(goals_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        
        print("✓ Saved goals data")
    
    def edit_goals(self):
        """Open dialog to edit strategic goals"""
        # Create popup dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Strategic Goals")
        dialog.geometry("700x700")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Load current data
        goals_data = self.load_goals_data()
        
        # Title
        tk.Label(
            dialog,
            text="Edit Strategic Goals (Year 1)",
            font=('Georgia', 16, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(pady=20)
        
        # Container for scrollable content
        content_container = tk.Frame(dialog, bg=self.colors['bg'])
        content_container.pack(fill='both', expand=True)
        
        # Scrollable frame
        canvas = tk.Canvas(content_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(content_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        
        canvas.pack(side="left", fill="both", expand=True, padx=(30, 0))
        scrollbar.pack(side="right", fill="y", padx=(0, 30))
        
        # Form fields
        fields = {}
        goal_keys = ['capital_target', 'risk_limit', 'current_capital', 'focus', 'priority']
        
        for goal_key in goal_keys:
            goal = goals_data.get(goal_key, {})
            
            # Goal frame
            goal_frame = tk.Frame(scrollable_frame, bg=self.colors['card_bg'], relief='solid', borderwidth=1)
            goal_frame.pack(fill='x', pady=10, padx=10)
            
            inner = tk.Frame(goal_frame, bg=self.colors['card_bg'])
            inner.pack(fill='x', padx=20, pady=15)
            
            fields[goal_key] = {}
            
            # Icon
            icon_frame = tk.Frame(inner, bg=self.colors['card_bg'])
            icon_frame.pack(anchor='w', pady=(0, 10))
            
            tk.Label(
                icon_frame,
                text="Icon (emoji):",
                font=('Georgia', 10, 'bold'),
                bg=self.colors['card_bg'],
                fg=self.colors['text_light']
            ).pack(anchor='w', pady=(0, 3))
            
            icon_row = tk.Frame(icon_frame, bg=self.colors['card_bg'])
            icon_row.pack(anchor='w')
            
            icon_entry = tk.Entry(
                icon_row,
                font=('Georgia', 11),
                bg=self.colors['content_bg'],
                fg=self.colors['text_light'],
                insertbackground=self.colors['gold'],
                width=10
            )
            icon_entry.insert(0, goal.get('icon', ''))
            icon_entry.pack(side='left', padx=(0, 5))
            self.add_entry_context_menu(icon_entry)
            fields[goal_key]['icon'] = icon_entry
            
            # Emoji picker button
            tk.Button(
                icon_row,
                text="Pick Emoji",
                font=('Georgia', 9),
                bg=self.colors['gold'],
                fg=self.colors['navy'],
                relief='flat',
                padx=10,
                pady=3,
                cursor='hand2',
                command=lambda e=icon_entry: self.show_emoji_picker(e)
            ).pack(side='left')
            
            # Label
            tk.Label(
                inner,
                text="Label:",
                font=('Georgia', 10, 'bold'),
                bg=self.colors['card_bg'],
                fg=self.colors['text_light']
            ).pack(anchor='w', pady=(0, 3))
            
            label_entry = tk.Entry(
                inner,
                font=('Georgia', 11),
                bg=self.colors['content_bg'],
                fg=self.colors['text_light'],
                insertbackground=self.colors['gold']
            )
            label_entry.insert(0, goal.get('label', ''))
            label_entry.pack(fill='x', pady=(0, 10))
            self.add_entry_context_menu(label_entry)
            fields[goal_key]['label'] = label_entry
            
            # Description
            tk.Label(
                inner,
                text="Description:",
                font=('Georgia', 10, 'bold'),
                bg=self.colors['card_bg'],
                fg=self.colors['text_light']
            ).pack(anchor='w', pady=(0, 3))
            
            desc_entry = tk.Entry(
                inner,
                font=('Georgia', 11),
                bg=self.colors['content_bg'],
                fg=self.colors['text_light'],
                insertbackground=self.colors['gold']
            )
            desc_entry.insert(0, goal.get('description', ''))
            desc_entry.pack(fill='x', pady=(0, 10))
            self.add_entry_context_menu(desc_entry)
            fields[goal_key]['description'] = desc_entry
            
            # Color
            tk.Label(
                inner,
                text="Color (gold/red/yellow/light/green):",
                font=('Georgia', 10, 'bold'),
                bg=self.colors['card_bg'],
                fg=self.colors['text_light']
            ).pack(anchor='w', pady=(0, 3))
            
            color_var = tk.StringVar(value=goal.get('color', 'light'))
            color_dropdown = ttk.Combobox(
                inner,
                textvariable=color_var,
                values=['gold', 'red', 'yellow', 'light', 'green'],
                state='readonly',
                width=15
            )
            color_dropdown.pack(anchor='w', pady=(0, 5))
            fields[goal_key]['color'] = color_var
        
        # Save function
        def save_and_close():
            new_data = {}
            for goal_key, goal_fields in fields.items():
                new_data[goal_key] = {
                    'icon': goal_fields['icon'].get(),
                    'label': goal_fields['label'].get(),
                    'description': goal_fields['description'].get(),
                    'color': goal_fields['color'].get()
                }
            
            self.save_goals_data(new_data)
            dialog.destroy()
            
            # Refresh dashboard to show updated data
            if self.current_section == 'dashboard':
                self.show_dashboard()
            
            messagebox.showinfo("Success", "Strategic goals updated! Refresh dashboard to see changes.")
        
        # Buttons
        btn_frame = tk.Frame(dialog, bg=self.colors['bg'])
        btn_frame.pack(pady=20)
        
        tk.Button(
            btn_frame,
            text="💾 Save & Close",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=save_and_close
        ).pack(side='left', padx=5)
        
        tk.Button(
            btn_frame,
            text="Cancel",
            font=('Georgia', 11),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=dialog.destroy
        ).pack(side='left', padx=5)
    
    def show_emoji_picker(self, target_entry):
        """Show emoji picker popup"""
        # Create popup
        picker = tk.Toplevel(self.root)
        picker.title("Pick an Emoji")
        picker.geometry("400x500")
        picker.configure(bg=self.colors['bg'])
        picker.transient(self.root)
        picker.grab_set()
        
        tk.Label(
            picker,
            text="Click an emoji to select it",
            font=('Georgia', 12, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(pady=15)
        
        # Scrollable frame for emojis
        canvas = tk.Canvas(picker, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(picker, orient="vertical", command=canvas.yview)
        emoji_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        emoji_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=emoji_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        
        canvas.pack(side="left", fill="both", expand=True, padx=(20, 0))
        scrollbar.pack(side="right", fill="y", padx=(0, 20))
        
        # Emoji categories
        categories = {
            "Business & Money": ["💰", "💵", "💴", "💶", "💷", "💳", "🏦", "📈", "📊", "📉", "💼", "🏢", "🏛️", "🏪", "🏬"],
            "Goals & Success": ["🎯", "🚀", "⭐", "🌟", "✨", "🏆", "🥇", "🥈", "🥉", "🎖️", "🏅", "✅", "☑️", "✔️"],
            "Strategy & Planning": ["🎲", "🧭", "🗺️", "📍", "📌", "🛡️", "⚔️", "🔱", "⚙️", "🔧", "🔨", "🛠️"],
            "Communication": ["📱", "📞", "☎️", "📧", "📨", "📩", "✉️", "📮", "📬", "📭", "📫", "🔔", "🔕", "📣", "📢"],
            "Food & Services": ["🍔", "🍕", "🍟", "🌭", "🥪", "🌮", "🌯", "🥗", "🍱", "🍜", "🍲", "🥘", "🍝", "🚚", "🚛"],
            "Symbols": ["⚡", "🔥", "💡", "💎", "🔑", "🎁", "📦", "📋", "📄", "📃", "🗂️", "📁", "📂", "🔒", "🔓"],
            "Arrows & Indicators": ["⬆️", "⬇️", "⬅️", "➡️", "↗️", "↘️", "↙️", "↖️", "⏫", "⏬", "▶️", "◀️", "🔼", "🔽"],
            "Other": ["🌐", "🌍", "🌎", "🌏", "🗓️", "📅", "⏰", "⏱️", "⏲️", "🕐", "📖", "📚", "🎓", "🔬", "🔭"]
        }
        
        def select_emoji(emoji):
            target_entry.delete(0, tk.END)
            target_entry.insert(0, emoji)
            picker.destroy()
        
        # Display emojis by category
        for category_name, emojis in categories.items():
            # Category header
            tk.Label(
                emoji_frame,
                text=category_name,
                font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'],
                fg=self.colors['gold'],
                anchor='w'
            ).pack(fill='x', padx=20, pady=(15, 5))
            
            # Emoji buttons in grid
            grid_frame = tk.Frame(emoji_frame, bg=self.colors['bg'])
            grid_frame.pack(fill='x', padx=20, pady=(0, 10))
            
            for idx, emoji in enumerate(emojis):
                btn = tk.Button(
                    grid_frame,
                    text=emoji,
                    font=('Segoe UI Emoji', 20),
                    bg=self.colors['card_bg'],
                    fg=self.colors['text_light'],
                    relief='flat',
                    width=2,
                    height=1,
                    cursor='hand2',
                    command=lambda e=emoji: select_emoji(e)
                )
                btn.grid(row=idx//8, column=idx%8, padx=3, pady=3)
    
    def create_financial_snapshot(self, parent, row):
        """Create quick financial snapshot - clean and informative"""
        # Full-width section
        section = tk.Frame(parent, bg=self.colors['bg'])
        section.grid(row=row, column=0, pady=(40, 60), padx=0, sticky='ew')
        section.grid_columnconfigure(0, weight=1)
        
        # Content area
        content = tk.Frame(section, bg=self.colors['bg'])
        content.pack(fill='x', padx=100)
        
        # Section title
        title = tk.Label(
            content,
            text="💰 FINANCIAL SNAPSHOT",
            font=('Georgia', 18, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        )
        title.pack(anchor='w', pady=(0, 25))
        
        # Load actual financial data from weekly tracking
        weekly_data = self.load_financial_spreadsheet()
        
        print(f"DEBUG: Loaded weekly data with {len(weekly_data)} weeks")
        print(f"DEBUG: Week data: {list(weekly_data.keys())}")
        
        # Calculate totals from all weeks
        total_revenue = 0
        total_expenses = 0
        total_taxes = 0
        
        for week_num, week_data in weekly_data.items():
            # Sum revenue
            for key, value in week_data.items():
                if key.startswith('revenue_'):
                    try:
                        total_revenue += float(value)
                    except:
                        pass
                elif key.startswith('expenses_'):
                    try:
                        total_expenses += float(value)
                    except:
                        pass
                elif key.startswith('taxes_'):
                    try:
                        total_taxes += float(value)
                    except:
                        pass
        
        # Calculate net and capital
        net_profit = total_revenue - total_expenses - total_taxes
        starting_capital = 1000.00
        current_capital = starting_capital + net_profit
        
        # Color code capital
        capital_color = self.colors['gold'] if current_capital >= 1000 else self.colors['warning_gold']
        if current_capital < 500:
            capital_color = self.colors['urgent_red']
        
        capital_status = "HEALTHY" if current_capital >= 2000 else "GROWING" if current_capital >= 1000 else "WARNING - Below Target"
        
        # Display metrics with better spacing
        metrics = [
            ("Current Capital", f"${current_capital:,.2f}", capital_color, "bold", 16),
            ("Status", capital_status, capital_color, "normal", 14),
            ("Total Revenue (YTD)", f"${total_revenue:,.2f}", self.colors['olive_green'] if total_revenue > 0 else self.colors['text_light'], "normal", 14),
            ("Total Expenses (YTD)", f"${total_expenses:,.2f}", self.colors['text_light'], "normal", 14),
            ("Total Taxes (YTD)", f"${total_taxes:,.2f}", self.colors['text_light'], "normal", 14),
            ("Net Profit/Loss", f"${net_profit:,.2f}", self.colors['olive_green'] if net_profit >= 0 else self.colors['urgent_red'], "bold", 14)
        ]
        
        for label, value, color, weight, size in metrics:
            metric_row = tk.Frame(content, bg=self.colors['bg'])
            metric_row.pack(fill='x', pady=10)
            
            tk.Label(
                metric_row,
                text=f"{label}:",
                font=('Georgia', size, 'bold'),
                bg=self.colors['bg'],
                fg=self.colors['gold']
            ).pack(side='left', padx=(0, 15))
            
            tk.Label(
                metric_row,
                text=value,
                font=('Georgia', size, weight),
                bg=self.colors['bg'],
                fg=color
            ).pack(side='left')
    
    def create_dashboard_section(self, parent, title, row):
        """Create section header"""
        header = tk.Label(
            parent,
            text=title,
            font=('Trajan Pro', 18, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['navy']
        )
        header.grid(row=row, column=0, pady=(20, 10), padx=40, sticky='w')
        
        divider = tk.Frame(parent, bg=self.colors['gold'], height=2)
        divider.grid(row=row, column=0, sticky='ew', padx=40)
    
    def get_current_capital(self):
        """Get current capital from financial data"""
        # Load weekly financial data
        weekly_data = self.load_financial_spreadsheet()
        
        # Calculate totals from all weeks
        total_revenue = 0
        total_expenses = 0
        total_taxes = 0
        
        for week_num, week_data in weekly_data.items():
            for key, value in week_data.items():
                try:
                    if key.startswith('revenue_'):
                        total_revenue += float(value)
                    elif key.startswith('expenses_'):
                        total_expenses += float(value)
                    elif key.startswith('taxes_'):
                        total_taxes += float(value)
                except:
                    pass
        
        # Calculate capital
        starting_capital = 1000.00
        net_profit = total_revenue - total_expenses - total_taxes
        return starting_capital + net_profit
    
    def show_home(self):
        """Display home/welcome screen with main logo"""
        self.clear_screen()
        self.current_section = 'home'
        
        # Create centered content frame
        content = tk.Frame(self.main_container, bg=self.colors['bg'])
        content.pack(expand=True, fill='both')
        
        # Center frame for logo
        center_frame = tk.Frame(content, bg=self.colors['bg'])
        center_frame.place(relx=0.5, rely=0.5, anchor='center')
        
        # Load and display main logo
        try:
            logo_path = Path(r"C:\Users\kriss\OneDrive\Pictures\Buisiness logo..png")
            if logo_path.exists():
                img = Image.open(logo_path)
                # Make it bigger for home screen
                img.thumbnail((800, 800), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                
                logo_label = tk.Label(
                    center_frame,
                    image=photo,
                    bg=self.colors['bg']
                )
                logo_label.image = photo
                logo_label.pack(pady=30)
            else:
                # Fallback text
                title = tk.Label(
                    center_frame,
                    text="K.A.R. & ATHENA\nHOLDINGS",
                    font=('Trajan Pro', 48, 'bold'),
                    bg=self.colors['bg'],
                    fg=self.colors['gold'],
                    justify='center'
                )
                title.pack(pady=30)
        except Exception as e:
            # Fallback text
            title = tk.Label(
                center_frame,
                text="K.A.R. & ATHENA\nHOLDINGS",
                font=('Trajan Pro', 48, 'bold'),
                bg=self.colors['bg'],
                fg=self.colors['gold'],
                justify='center'
            )
            title.pack(pady=30)
        
        # Vision statement (motto) below logo
        tagline = tk.Label(
            center_frame,
            text="We turn wisdom into action and action into legacy",
            font=('Georgia', 16, 'italic'),
            bg=self.colors['bg'],
            fg=self.colors['gold'],
            justify='center'
        )
        tagline.pack(pady=30)
    
    def show_tasks(self):
        """Display task/action items manager"""
        self.clear_screen()
        self.current_section = 'tasks'
        self.create_header("📋 TASK & ACTION ITEMS")
        
        # Load tasks
        self.tasks = self.load_tasks()
        
        # Top bar with filters and add button
        top_bar = tk.Frame(self.main_container, bg=self.colors['bg'])
        top_bar.pack(fill='x', padx=20, pady=15)
        
        # Filter buttons
        filter_frame = tk.Frame(top_bar, bg=self.colors['bg'])
        filter_frame.pack(side='left')
        
        tk.Label(
            filter_frame,
            text="Filter:",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(side='left', padx=(0, 10))
        
        self.task_filter = tk.StringVar(value="All")
        filters = ["All", "Not Started", "In Progress", "Completed", "High Priority", "Overdue"]
        
        for filter_name in filters:
            tk.Radiobutton(
                filter_frame,
                text=filter_name,
                variable=self.task_filter,
                value=filter_name,
                font=('Georgia', 10),
                bg=self.colors['bg'],
                fg=self.colors['text_light'],
                selectcolor=self.colors['card_bg'],
                activebackground=self.colors['bg'],
                activeforeground=self.colors['gold'],
                command=self.filter_tasks
            ).pack(side='left', padx=5)
        
        # Add task button
        tk.Button(
            top_bar,
            text="➕ Add New Task",
            font=('Georgia', 12, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=self.add_new_task
        ).pack(side='right')
        
        # Scrollable task list
        list_container = tk.Frame(self.main_container, bg=self.colors['bg'])
        list_container.pack(fill='both', expand=True, padx=20, pady=10)
        
        canvas = tk.Canvas(list_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
        self.task_list_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        self.task_list_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.task_list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Display tasks
        self.display_tasks()
    
    def show_contacts(self):
        """Display contact/network manager"""
        self.clear_screen()
        self.current_section = 'contacts'
        self.create_header("👥 CONTACT & NETWORK MANAGER")
        
        # Load contacts
        self.contacts = self.load_contacts()
        
        # Top bar with search, filters, and add button
        top_bar = tk.Frame(self.main_container, bg=self.colors['bg'])
        top_bar.pack(fill='x', padx=20, pady=15)
        
        # Search bar
        search_frame = tk.Frame(top_bar, bg=self.colors['bg'])
        search_frame.pack(side='left', fill='x', expand=True, padx=(0, 20))
        
        tk.Label(
            search_frame,
            text="🔍 Search:",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(side='left', padx=(0, 10))
        
        self.contact_search_var = tk.StringVar()
        self.contact_search_var.trace('w', lambda *args: self.filter_contacts())
        
        search_entry = tk.Entry(
            search_frame,
            textvariable=self.contact_search_var,
            font=('Georgia', 11),
            bg=self.colors['content_bg'],
            fg=self.colors['text_light'],
            insertbackground=self.colors['gold'],
            width=30
        )
        search_entry.pack(side='left', fill='x', expand=True)
        self.add_entry_context_menu(search_entry)
        
        # Filter by tag
        filter_frame = tk.Frame(top_bar, bg=self.colors['bg'])
        filter_frame.pack(side='left', padx=(0, 20))
        
        tk.Label(
            filter_frame,
            text="Filter:",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(side='left', padx=(0, 10))
        
        self.contact_filter = tk.StringVar(value="All")
        filters = ["All", "Client", "Partner", "Investor", "Vendor", "Team"]
        
        filter_dropdown = ttk.Combobox(
            filter_frame,
            textvariable=self.contact_filter,
            values=filters,
            state='readonly',
            width=12
        )
        filter_dropdown.pack(side='left')
        filter_dropdown.bind('<<ComboboxSelected>>', lambda e: self.filter_contacts())
        
        # Add contact button
        tk.Button(
            top_bar,
            text="➕ Add New Contact",
            font=('Georgia', 12, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=self.add_new_contact
        ).pack(side='right')
        
        # Scrollable contact list
        list_container = tk.Frame(self.main_container, bg=self.colors['bg'])
        list_container.pack(fill='both', expand=True, padx=20, pady=10)
        
        canvas = tk.Canvas(list_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
        self.contact_list_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        self.contact_list_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.contact_list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Display contacts
        self.display_contacts()
    
    # ===== OPERATIONS TABS =====
    
    def create_employees_tab(self, parent):
        """Create the employees management tab"""
        # Load employees data
        employees_file = self.base_dir / "operations" / "employees.json"
        if employees_file.exists():
            with open(employees_file, 'r') as f:
                self.employees = json.load(f)
        else:
            self.employees = []
        
        # Top bar with add button
        top_bar = tk.Frame(parent, bg=self.colors['bg'])
        top_bar.pack(fill='x', padx=20, pady=15)
        
        tk.Label(
            top_bar,
            text="Employee Management",
            font=('Georgia', 14, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(side='left')
        
        tk.Button(
            top_bar,
            text="➕ Add Employee",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            activebackground=self.colors['gold'],
            activeforeground=self.colors['navy'],
            padx=15,
            pady=8,
            cursor='hand2',
            command=self.add_employee
        ).pack(side='right')
        
        # Scrollable employee list
        list_container = tk.Frame(parent, bg=self.colors['bg'])
        list_container.pack(fill='both', expand=True, padx=20, pady=10)
        
        canvas = tk.Canvas(list_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
        employees_list_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        employees_list_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=employees_list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Display employees
        for emp in self.employees:
            self.create_employee_card(employees_list_frame, emp)
    
    def create_charities_tab(self, parent):
        """Create the charities/donations management tab"""
        # Load charities data
        charities_file = self.base_dir / "operations" / "charities.json"
        if charities_file.exists():
            with open(charities_file, 'r') as f:
                self.charities = json.load(f)
        else:
            self.charities = []
        
        # Top bar with add button
        top_bar = tk.Frame(parent, bg=self.colors['bg'])
        top_bar.pack(fill='x', padx=20, pady=15)
        
        tk.Label(
            top_bar,
            text="Charitable Donations",
            font=('Georgia', 14, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(side='left')
        
        tk.Button(
            top_bar,
            text="➕ Add Donation",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            activebackground=self.colors['gold'],
            activeforeground=self.colors['navy'],
            padx=15,
            pady=8,
            cursor='hand2',
            command=self.add_charity
        ).pack(side='right')
        
        # Scrollable charities list
        list_container = tk.Frame(parent, bg=self.colors['bg'])
        list_container.pack(fill='both', expand=True, padx=20, pady=10)
        
        canvas = tk.Canvas(list_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
        charities_list_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        charities_list_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=charities_list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Display charities
        for charity in self.charities:
            self.create_charity_card(charities_list_frame, charity)
    
    def create_inventory_tab(self, parent):
        """Create the inventory management tab"""
        # Load inventory data
        inventory_file = self.base_dir / "operations" / "inventory.json"
        if inventory_file.exists():
            with open(inventory_file, 'r') as f:
                self.inventory = json.load(f)
        else:
            self.inventory = []
        
        # Top bar with add button
        top_bar = tk.Frame(parent, bg=self.colors['bg'])
        top_bar.pack(fill='x', padx=20, pady=15)
        
        tk.Label(
            top_bar,
            text="Inventory Management",
            font=('Georgia', 14, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(side='left')
        
        tk.Button(
            top_bar,
            text="➕ Add Item",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            activebackground=self.colors['gold'],
            activeforeground=self.colors['navy'],
            padx=15,
            pady=8,
            cursor='hand2',
            command=self.add_inventory_item
        ).pack(side='right')
        
        # Scrollable inventory list
        list_container = tk.Frame(parent, bg=self.colors['bg'])
        list_container.pack(fill='both', expand=True, padx=20, pady=10)
        
        canvas = tk.Canvas(list_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
        inventory_list_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        inventory_list_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=inventory_list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Display inventory
        for item in self.inventory:
            self.create_inventory_card(inventory_list_frame, item)
    
    def create_assets_tab(self, parent):
        """Create the assets management tab"""
        # Load assets data
        assets_file = self.base_dir / "operations" / "assets.json"
        if assets_file.exists():
            with open(assets_file, 'r') as f:
                self.assets = json.load(f)
        else:
            self.assets = []
        
        # Top bar with add button
        top_bar = tk.Frame(parent, bg=self.colors['bg'])
        top_bar.pack(fill='x', padx=20, pady=15)
        
        tk.Label(
            top_bar,
            text="Asset Management",
            font=('Georgia', 14, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(side='left')
        
        tk.Button(
            top_bar,
            text="➕ Add Asset",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            activebackground=self.colors['gold'],
            activeforeground=self.colors['navy'],
            padx=15,
            pady=8,
            cursor='hand2',
            command=self.add_asset
        ).pack(side='right')
        
        # Scrollable assets list
        list_container = tk.Frame(parent, bg=self.colors['bg'])
        list_container.pack(fill='both', expand=True, padx=20, pady=10)
        
        canvas = tk.Canvas(list_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
        assets_list_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        assets_list_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=assets_list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Display assets
        for asset in self.assets:
            self.create_asset_card(assets_list_frame, asset)
    
    def show_corporate(self):
        """Display corporate section"""
        self.current_section = 'corporate'
        self.show_section_with_files(
            "🏢 CORPORATE & STRATEGIC",
            [
                ("About Us", "corporate-structure", "about-us.md"),
                ("Vision & Strategy", "corporate-structure", "vision-strategy.md"),
                ("Governance", "corporate-structure", "governance.md")
            ]
        )
    
    def show_portfolio(self):
        """Display portfolio section with editable project tabs"""
        self.clear_screen()
        self.current_section = 'portfolio'
        self.save_context = {'portfolio_widgets': {}}
        self.create_header("📁 PORTFOLIO")
        
        # Load project names from settings (or use defaults)
        if not hasattr(self, 'portfolio_names'):
            self.portfolio_names = {
                1: "Project 1",
                2: "Project 2", 
                3: "Project 3"
            }
        
        # Create search bar above tabs
        search_frame = tk.Frame(self.main_container, bg=self.colors['card_bg'], relief='solid', borderwidth=1)
        search_frame.pack(fill='x', padx=20, pady=(15, 10))
        
        tk.Label(
            search_frame,
            text="🔍 Search Across All Projects:",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light']
        ).pack(side='left', padx=15, pady=10)
        
        self.portfolio_search_var = tk.StringVar()
        search_entry = tk.Entry(
            search_frame,
            textvariable=self.portfolio_search_var,
            font=('Georgia', 11),
            bg=self.colors['content_bg'],
            fg=self.colors['text_light'],
            insertbackground=self.colors['gold'],
            relief='solid',
            borderwidth=1,
            width=40
        )
        search_entry.pack(side='left', padx=5)
        search_entry.bind('<KeyRelease>', lambda e: self.search_portfolio())
        
        # Add context menu
        self.add_entry_context_menu(search_entry)
        
        # Clear button
        clear_btn = tk.Button(
            search_frame,
            text="✕ Clear",
            font=('Georgia', 10),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            relief='flat',
            padx=10,
            pady=5,
            cursor='hand2',
            command=lambda: self.clear_portfolio_search()
        )
        clear_btn.pack(side='left', padx=5)
        
        # Match counter
        self.search_match_label = tk.Label(
            search_frame,
            text="",
            font=('Georgia', 10),
            bg=self.colors['card_bg'],
            fg=self.colors['text_dark']
        )
        self.search_match_label.pack(side='left', padx=10, pady=10)
        
        # Export button
        export_btn = tk.Button(
            search_frame,
            text="📥 Export All to PDF",
            font=('Georgia', 10),
            bg=self.colors['olive_green'],
            fg='white',
            relief='flat',
            padx=15,
            pady=5,
            cursor='hand2',
            command=self.export_portfolio_to_pdf
        )
        export_btn.pack(side='right', padx=15, pady=10)
        
        # Create notebook for tabs
        style = ttk.Style()
        style.theme_use('default')
        style.configure('TNotebook', background=self.colors['bg'], borderwidth=0)
        style.configure('TNotebook.Tab', 
                       background=self.colors['cream'],
                       foreground=self.colors['navy'],
                       padding=[20, 10],
                       font=('Georgia', 11, 'bold'))
        style.map('TNotebook.Tab',
                 background=[('selected', self.colors['gold'])],
                 foreground=[('selected', self.colors['navy'])])
        
        self.portfolio_notebook = ttk.Notebook(self.main_container)
        self.portfolio_notebook.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Create 3 project tabs
        for i in range(1, 4):
            tab_frame = tk.Frame(self.portfolio_notebook, bg=self.colors['bg'])
            self.portfolio_notebook.add(tab_frame, text=self.portfolio_names[i])
            
            # Create editable project view
            self.create_project_tab(tab_frame, i)
    
    def create_project_tab(self, parent, project_num):
        """Create an editable project tab"""
        # Top bar with rename button
        top_bar = tk.Frame(parent, bg=self.colors['card_bg'], height=60)
        top_bar.pack(fill='x', padx=20, pady=(20, 0))
        top_bar.pack_propagate(False)
        
        rename_btn = tk.Button(
            top_bar,
            text="✏️ Rename Tab",
            font=('Georgia', 11),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=15,
            pady=5,
            cursor='hand2',
            command=lambda: self.rename_portfolio_tab(project_num)
        )
        rename_btn.pack(side='left', padx=15, pady=10)
        
        # Save indicator for this project
        save_indicator = tk.Label(
            top_bar,
            text="",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['olive_green']
        )
        save_indicator.pack(side='left', padx=20, pady=10)
        
        # Store indicator reference
        if not hasattr(self, 'portfolio_save_indicators'):
            self.portfolio_save_indicators = {}
        self.portfolio_save_indicators[project_num] = save_indicator
        
        # Content area
        content_frame = tk.Frame(parent, bg=self.colors['bg'])
        content_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Text editor
        text_widget = scrolledtext.ScrolledText(
            content_frame,
            wrap=tk.WORD,
            font=('Georgia', 11),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            padx=30,
            pady=30,
            relief='flat',
            insertbackground=self.colors['gold'],
            spacing1=5,
            spacing3=5
        )
        text_widget.pack(fill='both', expand=True)
        
        # Add right-click context menu for copy/paste
        self.add_text_context_menu(text_widget)
        
        # Auto-save on content change (with delay to avoid saving on every keystroke)
        text_widget.bind('<KeyRelease>', lambda e: self.schedule_portfolio_autosave(project_num, text_widget))
        text_widget.bind('<FocusOut>', lambda e: self.auto_save_portfolio(project_num, text_widget))
        
        # Load existing content if available
        project_file = self.base_dir / "portfolio" / f"project-{project_num}.md"
        if project_file.exists():
            with open(project_file, 'r', encoding='utf-8') as f:
                content = f.read()
            text_widget.insert('1.0', content)
        else:
            # Default template
            template = f"""# {self.portfolio_names[project_num]}

## Overview
Describe this opportunity/project here...

## Status
- [ ] Research
- [ ] Planning
- [ ] In Progress
- [ ] Complete

## Key Details
- **Industry**: 
- **Target Market**: 
- **Investment Required**: $
- **Potential Revenue**: $

## Notes
Add your notes and analysis here...
"""
            text_widget.insert('1.0', template)
        
        # Store widget reference for saving
        self.save_context['portfolio_widgets'][project_num] = text_widget
    
    def rename_portfolio_tab(self, project_num):
        """Rename a portfolio tab"""
        # Create popup dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Rename Tab")
        dialog.geometry("400x150")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(
            dialog,
            text=f"Enter new name for {self.portfolio_names[project_num]}:",
            font=('Georgia', 12),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(pady=20)
        
        entry = tk.Entry(
            dialog,
            font=('Georgia', 12),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            insertbackground=self.colors['gold'],
            width=30
        )
        entry.insert(0, self.portfolio_names[project_num])
        entry.pack(pady=10)
        entry.focus()
        entry.select_range(0, tk.END)
        
        # Add context menu for copy/paste
        self.add_entry_context_menu(entry)
        
        def save_name():
            new_name = entry.get().strip()
            if new_name:
                self.portfolio_names[project_num] = new_name
                self.save_portfolio_names()
                dialog.destroy()
                self.show_portfolio()  # Refresh to show new name
        
        btn_frame = tk.Frame(dialog, bg=self.colors['bg'])
        btn_frame.pack(pady=10)
        
        tk.Button(
            btn_frame,
            text="Save",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=20,
            pady=5,
            cursor='hand2',
            command=save_name
        ).pack(side='left', padx=5)
        
        tk.Button(
            btn_frame,
            text="Cancel",
            font=('Georgia', 11),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            relief='flat',
            padx=20,
            pady=5,
            cursor='hand2',
            command=dialog.destroy
        ).pack(side='left', padx=5)
        
        entry.bind('<Return>', lambda e: save_name())
        entry.bind('<Escape>', lambda e: dialog.destroy())
    
    def save_project_content(self, project_num, text_widget):
        """Save project content to file"""
        content = text_widget.get('1.0', 'end-1c')
        project_file = self.base_dir / "portfolio" / f"project-{project_num}.md"
        
        with open(project_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        messagebox.showinfo("Success", f"Project {project_num} saved!")
    
    def auto_save_portfolio(self, project_num, text_widget):
        """Auto-save portfolio content (silent, no popup)"""
        try:
            content = text_widget.get('1.0', 'end-1c')
            project_file = self.base_dir / "portfolio" / f"project-{project_num}.md"
            project_file.parent.mkdir(exist_ok=True)
            
            with open(project_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # Show visual indicator
            if hasattr(self, 'portfolio_save_indicators') and project_num in self.portfolio_save_indicators:
                self.show_save_indicator(
                    self.portfolio_save_indicators[project_num], 
                    f"✓ Saved {self.portfolio_names[project_num]}"
                )
            
            print(f"✓ Auto-saved {self.portfolio_names[project_num]}")
        except Exception as e:
            print(f"Portfolio auto-save error: {str(e)}")
    
    def schedule_portfolio_autosave(self, project_num, text_widget):
        """Schedule auto-save after typing stops (debounced)"""
        # Cancel previous scheduled save if exists
        if hasattr(self, '_portfolio_save_job') and self._portfolio_save_job:
            self.root.after_cancel(self._portfolio_save_job)
        
        # Schedule save for 2 seconds after last keystroke
        self._portfolio_save_job = self.root.after(2000, 
            lambda: self.auto_save_portfolio(project_num, text_widget))
    
    def save_portfolio_names(self):
        """Save portfolio tab names to JSON"""
        names_file = self.base_dir / "portfolio" / "tab-names.json"
        with open(names_file, 'w', encoding='utf-8') as f:
            json.dump(self.portfolio_names, f, indent=2)
    
    def load_portfolio_names(self):
        """Load portfolio tab names from JSON"""
        names_file = self.base_dir / "portfolio" / "tab-names.json"
        if names_file.exists():
            with open(names_file, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
                # Convert string keys to int
                self.portfolio_names = {int(k): v for k, v in loaded.items()}
    
    def search_portfolio(self):
        """Search across all portfolio tabs and highlight matches"""
        search_text = self.portfolio_search_var.get().strip()
        
        # Clear all previous highlights
        for project_num, text_widget in self.save_context.get('portfolio_widgets', {}).items():
            text_widget.tag_remove('search_highlight', '1.0', 'end')
        
        if not search_text:
            self.search_match_label.config(text="")
            return
        
        total_matches = 0
        first_match_project = None
        
        # Search each project
        for project_num, text_widget in self.save_context.get('portfolio_widgets', {}).items():
            content = text_widget.get('1.0', 'end-1c')
            matches = 0
            
            # Find all occurrences (case-insensitive)
            start_idx = '1.0'
            while True:
                pos = text_widget.search(search_text, start_idx, stopindex='end', nocase=True)
                if not pos:
                    break
                
                # Calculate end position
                end_pos = f"{pos}+{len(search_text)}c"
                
                # Highlight this match
                text_widget.tag_add('search_highlight', pos, end_pos)
                
                matches += 1
                total_matches += 1
                
                # Remember first match
                if first_match_project is None:
                    first_match_project = project_num
                
                # Move to next position
                start_idx = end_pos
            
            # Configure highlight tag
            text_widget.tag_config('search_highlight', 
                                  background=self.colors['warning_gold'],
                                  foreground=self.colors['navy'])
        
        # Update match counter
        if total_matches > 0:
            self.search_match_label.config(
                text=f"Found {total_matches} match{'es' if total_matches != 1 else ''}",
                fg=self.colors['olive_green']
            )
            
            # Jump to first match tab
            if first_match_project:
                self.portfolio_notebook.select(first_match_project - 1)
        else:
            self.search_match_label.config(
                text="No matches found",
                fg=self.colors['urgent_red']
            )
    
    def clear_portfolio_search(self):
        """Clear search and remove all highlights"""
        self.portfolio_search_var.set("")
        self.search_match_label.config(text="")
        
        # Remove all highlights
        for project_num, text_widget in self.save_context.get('portfolio_widgets', {}).items():
            text_widget.tag_remove('search_highlight', '1.0', 'end')
    
    def export_portfolio_to_pdf(self):
        """Export all portfolio projects to PDF"""
        try:
            from tkinter import filedialog
            import markdown
            from datetime import datetime
            
            # Ask user where to save
            filename = filedialog.asksaveasfilename(
                defaultextension=".html",
                filetypes=[("HTML files", "*.html"), ("All files", "*.*")],
                initialfile=f"portfolio_{datetime.now().strftime('%Y%m%d')}.html"
            )
            
            if not filename:
                return  # User cancelled
            
            # Create HTML document
            html_content = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>K.A.R. & Athena Holdings - Portfolio</title>
    <style>
        body {
            font-family: Georgia, serif;
            max-width: 800px;
            margin: 40px auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .header {
            text-align: center;
            background-color: #0f1419;
            color: #D4AF37;
            padding: 30px;
            margin-bottom: 40px;
        }
        .project {
            background-color: white;
            padding: 30px;
            margin-bottom: 30px;
            border-left: 5px solid #D4AF37;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        h1 { color: #D4AF37; margin: 0; }
        h2 { color: #0f1419; border-bottom: 2px solid #D4AF37; padding-bottom: 10px; }
        h3 { color: #2E7D32; }
        .footer {
            text-align: center;
            color: #888;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 2px solid #D4AF37;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>K.A.R. & ATHENA HOLDINGS</h1>
        <p>Portfolio Export - """ + datetime.now().strftime('%B %d, %Y') + """</p>
    </div>
"""
            
            # Add each project
            for project_num in range(1, 4):
                project_file = self.base_dir / "portfolio" / f"project-{project_num}.md"
                
                if project_file.exists():
                    with open(project_file, 'r', encoding='utf-8') as f:
                        md_content = f.read()
                    
                    # Convert markdown to HTML
                    html_body = markdown.markdown(md_content)
                    
                    html_content += f"""
    <div class="project">
        <h2>{self.portfolio_names[project_num]}</h2>
        {html_body}
    </div>
"""
                else:
                    html_content += f"""
    <div class="project">
        <h2>{self.portfolio_names[project_num]}</h2>
        <p><em>No content yet</em></p>
    </div>
"""
            
            # Close HTML
            html_content += """
    <div class="footer">
        <p>Generated by K.A.R. & Athena Holdings Business Management System</p>
    </div>
</body>
</html>
"""
            
            # Save HTML file
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            messagebox.showinfo("Success", 
                f"Portfolio exported to HTML:\n{filename}\n\n" +
                "You can open this in a browser and print to PDF, " +
                "or use a browser's 'Print to PDF' feature.")
            print(f"✓ Exported portfolio to {filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not export portfolio: {str(e)}")
            print(f"Portfolio export error: {str(e)}")
    
    def show_financial(self):
        """Display financial section with Excel-style spreadsheet"""
        self.clear_screen()
        self.current_section = 'financial'
        self.create_header("💰 FINANCIAL TRACKING")
        
        # Main container with scrolling
        canvas = tk.Canvas(self.main_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Enable mouse wheel scrolling
        def on_mousewheel(event):
            try:
                if canvas.winfo_exists():
                    canvas.yview_scroll(int(-1*(event.delta/120)), "units")
            except:
                pass
        
        canvas.bind("<MouseWheel>", on_mousewheel)
        scrollable_frame.bind("<MouseWheel>", on_mousewheel)
        
        def bind_scroll(event):
            canvas.bind_all("<MouseWheel>", on_mousewheel)
        def unbind_scroll(event):
            canvas.unbind_all("<MouseWheel>")
        
        canvas.bind("<Enter>", bind_scroll)
        canvas.bind("<Leave>", unbind_scroll)
        
        canvas.pack(side="left", fill="both", expand=True, padx=20, pady=20)
        scrollbar.pack(side="right", fill="y")
        
        # Load existing data
        self.financial_data = self.load_financial_spreadsheet()
        
        # Week selector
        self.create_week_selector(scrollable_frame)
        
        # Weekly spreadsheet
        self.create_weekly_spreadsheet(scrollable_frame)
        
        # Quarterly summary
        self.create_quarterly_summary(scrollable_frame)
        
        # Yearly summary
        self.create_yearly_summary(scrollable_frame)
        
        # Load Week 1 data if it exists (default week)
        if "1" in self.financial_data:
            self.load_week_data()
        
        # Initialize summaries with existing data
        self.update_quarterly_summary()
        self.update_yearly_summary()
    
    def create_week_selector(self, parent):
        """Create week selector dropdown"""
        selector_frame = tk.Frame(parent, bg=self.colors['bg'])
        selector_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(
            selector_frame,
            text="Select Week:",
            font=('Georgia', 12, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(side='left', padx=10)
        
        # Week dropdown - default to Week 1 for easier tracking
        self.week_var = tk.StringVar(value="Week 1")
        week_dropdown = ttk.Combobox(
            selector_frame,
            textvariable=self.week_var,
            values=[f"Week {i}" for i in range(1, 53)],
            state='readonly',
            width=15,
            font=('Georgia', 11)
        )
        week_dropdown.pack(side='left', padx=10)
        week_dropdown.bind('<<ComboboxSelected>>', lambda e: self.load_week_data())
        
        # Current week button for quick access
        current_week = datetime.now().isocalendar()[1]
        current_btn = tk.Button(
            selector_frame,
            text=f"→ Current Week ({current_week})",
            font=('Georgia', 10),
            bg=self.colors['content_bg'],
            fg=self.colors['text_light'],
            relief='flat',
            padx=15,
            pady=8,
            cursor='hand2',
            command=lambda: self.jump_to_week(current_week)
        )
        current_btn.pack(side='left', padx=10)
        
        # Save button (now optional with auto-save)
        save_btn = tk.Button(
            selector_frame,
            text="💾 Save All (Auto-saves on field exit)",
            font=('Georgia', 10),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=self.save_week_data
        )
        save_btn.pack(side='left', padx=10)
        
        # Save indicator (shows briefly when auto-save happens)
        self.financial_save_indicator = tk.Label(
            selector_frame,
            text="",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['olive_green']
        )
        self.financial_save_indicator.pack(side='left', padx=10)
        
        # Export button
        export_btn = tk.Button(
            selector_frame,
            text="📥 Export to CSV",
            font=('Georgia', 10),
            bg=self.colors['olive_green'],
            fg='white',
            relief='flat',
            padx=15,
            pady=8,
            cursor='hand2',
            command=self.export_financial_to_csv
        )
        export_btn.pack(side='right', padx=10)
    
    def jump_to_week(self, week_num):
        """Jump to a specific week"""
        self.week_var.set(f"Week {week_num}")
        self.load_week_data()
    
    def create_weekly_spreadsheet(self, parent):
        """Create Excel-style spreadsheet for weekly financial data"""
        # Container
        sheet_frame = tk.Frame(parent, bg=self.colors['card_bg'], relief='solid', borderwidth=2)
        sheet_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Title
        tk.Label(
            sheet_frame,
            text="WEEKLY FINANCIAL SHEET",
            font=('Trajan Pro', 14, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['gold']
        ).pack(pady=10)
        
        # Create spreadsheet grid
        self.financial_entries = {}
        
        # Revenue section
        self.create_spreadsheet_category(sheet_frame, "REVENUE", [
            "Project Income",
            "Service Revenue",
            "Consulting",
            "Other Income"
        ], 'revenue')
        
        # Expenses section
        self.create_spreadsheet_category(sheet_frame, "EXPENSES", [
            "Operating Costs",
            "Marketing & Advertising",
            "Supplies & Materials",
            "Vehicle Costs",
            "Utilities",
            "Rent/Lease",
            "Insurance",
            "Professional Services",
            "Other Expenses"
        ], 'expenses')
        
        # Tax section
        self.create_spreadsheet_category(sheet_frame, "TAXES & DEDUCTIONS", [
            "Income Tax",
            "Sales Tax",
            "Property Tax",
            "Other Taxes"
        ], 'taxes')
        
        # Totals
        self.create_weekly_totals(sheet_frame)
    
    def create_spreadsheet_category(self, parent, title, items, category_key):
        """Create a category section in the spreadsheet"""
        cat_frame = tk.Frame(parent, bg=self.colors['card_bg'])
        cat_frame.pack(fill='x', padx=15, pady=10)
        
        # Category header
        header = tk.Label(
            cat_frame,
            text=title,
            font=('Georgia', 12, 'bold'),
            bg=self.colors['navy'],
            fg=self.colors['gold'],
            anchor='w',
            padx=10,
            pady=5
        )
        header.grid(row=0, column=0, columnspan=2, sticky='ew', pady=(0, 5))
        
        # Grid headers
        tk.Label(
            cat_frame,
            text="Description",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['content_bg'],
            fg=self.colors['text_light'],
            width=30,
            anchor='w',
            padx=5
        ).grid(row=1, column=0, sticky='ew')
        
        tk.Label(
            cat_frame,
            text="Amount ($)",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['content_bg'],
            fg=self.colors['text_light'],
            width=15,
            anchor='center'
        ).grid(row=1, column=1, sticky='ew')
        
        # Item rows
        for idx, item in enumerate(items, start=2):
            # Description label
            tk.Label(
                cat_frame,
                text=item,
                font=('Georgia', 10),
                bg=self.colors['card_bg'],
                fg=self.colors['text_light'],
                anchor='w',
                padx=10
            ).grid(row=idx, column=0, sticky='ew', pady=2)
            
            # Amount entry
            entry_key = f"{category_key}_{item.lower().replace(' ', '_').replace('&', 'and').replace('/', '_')}"
            entry = tk.Entry(
                cat_frame,
                font=('Georgia', 11),
                bg=self.colors['content_bg'],
                fg=self.colors['text_light'],
                insertbackground=self.colors['gold'],
                relief='solid',
                borderwidth=1,
                justify='right',
                width=15
            )
            entry.insert(0, "0.00")
            entry.grid(row=idx, column=1, sticky='ew', padx=5, pady=2)
            
            # Add context menu
            self.add_entry_context_menu(entry)
            
            # Bind calculation update and auto-save
            entry.bind('<KeyRelease>', lambda e: self.update_weekly_totals())
            entry.bind('<FocusOut>', lambda e: self.auto_save_on_change(e.widget))
            
            # Store reference
            self.financial_entries[entry_key] = entry
    
    def create_weekly_totals(self, parent):
        """Create totals section for weekly sheet"""
        totals_frame = tk.Frame(parent, bg=self.colors['navy'], relief='solid', borderwidth=2)
        totals_frame.pack(fill='x', padx=15, pady=15)
        
        tk.Label(
            totals_frame,
            text="WEEKLY SUMMARY",
            font=('Trajan Pro', 13, 'bold'),
            bg=self.colors['navy'],
            fg=self.colors['gold']
        ).pack(pady=10)
        
        # Create summary labels
        self.weekly_revenue_label = tk.Label(
            totals_frame,
            text="Total Revenue: $0.00",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['navy'],
            fg=self.colors['text_light']
        )
        self.weekly_revenue_label.pack(anchor='w', padx=20, pady=3)
        
        self.weekly_expenses_label = tk.Label(
            totals_frame,
            text="Total Expenses: $0.00",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['navy'],
            fg=self.colors['text_light']
        )
        self.weekly_expenses_label.pack(anchor='w', padx=20, pady=3)
        
        self.weekly_taxes_label = tk.Label(
            totals_frame,
            text="Total Taxes: $0.00",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['navy'],
            fg=self.colors['text_light']
        )
        self.weekly_taxes_label.pack(anchor='w', padx=20, pady=3)
        
        tk.Frame(totals_frame, bg=self.colors['gold'], height=2).pack(fill='x', padx=20, pady=8)
        
        self.weekly_net_label = tk.Label(
            totals_frame,
            text="Net Profit/Loss: $0.00",
            font=('Georgia', 13, 'bold'),
            bg=self.colors['navy'],
            fg=self.colors['olive_green']
        )
        self.weekly_net_label.pack(anchor='w', padx=20, pady=(3, 10))
    
    def create_quarterly_summary(self, parent):
        """Create quarterly summary view"""
        quarter_frame = tk.Frame(parent, bg=self.colors['card_bg'], relief='solid', borderwidth=2)
        quarter_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(
            quarter_frame,
            text="QUARTERLY SUMMARY",
            font=('Trajan Pro', 14, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['gold']
        ).pack(pady=10)
        
        # Placeholder for quarterly data
        self.quarterly_text = tk.Text(
            quarter_frame,
            font=('Georgia', 10),
            bg=self.colors['content_bg'],
            fg=self.colors['text_light'],
            height=8,
            relief='flat',
            padx=15,
            pady=10
        )
        self.quarterly_text.pack(fill='x', padx=15, pady=(0, 15))
        self.quarterly_text.insert('1.0', "Quarterly data will be calculated from weekly entries...")
        self.quarterly_text.config(state='disabled')
    
    def create_yearly_summary(self, parent):
        """Create yearly summary view"""
        yearly_frame = tk.Frame(parent, bg=self.colors['card_bg'], relief='solid', borderwidth=2)
        yearly_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(
            yearly_frame,
            text="YEARLY SUMMARY",
            font=('Trajan Pro', 14, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['gold']
        ).pack(pady=10)
        
        # Placeholder for yearly data
        self.yearly_text = tk.Text(
            yearly_frame,
            font=('Georgia', 10),
            bg=self.colors['content_bg'],
            fg=self.colors['text_light'],
            height=8,
            relief='flat',
            padx=15,
            pady=10
        )
        self.yearly_text.pack(fill='x', padx=15, pady=(0, 15))
        self.yearly_text.insert('1.0', "Yearly data will be calculated from weekly/quarterly entries...")
        self.yearly_text.config(state='disabled')
    
    def update_weekly_totals(self):
        """Calculate and update weekly totals"""
        try:
            # Calculate revenue
            revenue = sum(float(self.financial_entries[k].get() or 0) 
                         for k in self.financial_entries if k.startswith('revenue_'))
            
            # Calculate expenses
            expenses = sum(float(self.financial_entries[k].get() or 0)
                          for k in self.financial_entries if k.startswith('expenses_'))
            
            # Calculate taxes
            taxes = sum(float(self.financial_entries[k].get() or 0)
                       for k in self.financial_entries if k.startswith('taxes_'))
            
            # Calculate net
            net = revenue - expenses - taxes
            
            # Update labels
            self.weekly_revenue_label.config(text=f"Total Revenue: ${revenue:,.2f}")
            self.weekly_expenses_label.config(text=f"Total Expenses: ${expenses:,.2f}")
            self.weekly_taxes_label.config(text=f"Total Taxes: ${taxes:,.2f}")
            
            # Color code net
            net_color = self.colors['olive_green'] if net >= 0 else self.colors['urgent_red']
            self.weekly_net_label.config(
                text=f"Net Profit/Loss: ${net:,.2f}",
                fg=net_color
            )
            
        except ValueError:
            pass
    
    def format_currency_entry(self, entry):
        """Format entry field as currency when focus is lost"""
        try:
            value = float(entry.get() or 0)
            entry.delete(0, tk.END)
            entry.insert(0, f"{value:.2f}")
        except ValueError:
            entry.delete(0, tk.END)
            entry.insert(0, "0.00")
    
    def show_save_indicator(self, label_widget, message):
        """Show a temporary save indicator that fades out"""
        # Cancel any existing fade job for this widget
        if hasattr(label_widget, '_fade_job') and label_widget._fade_job:
            self.root.after_cancel(label_widget._fade_job)
        
        # Show the message
        label_widget.config(text=message)
        
        # Schedule fade out after 2 seconds
        label_widget._fade_job = self.root.after(2000, lambda: label_widget.config(text=""))
    
    def auto_save_on_change(self, entry):
        """Auto-save when field loses focus - combines formatting and saving"""
        # First format the currency
        self.format_currency_entry(entry)
        
        # Then auto-save (silent, no popup)
        try:
            week_num = self.week_var.get().replace("Week ", "")
            week_data = {}
            
            for key, entry_widget in self.financial_entries.items():
                week_data[key] = entry_widget.get()
            
            self.financial_data[week_num] = week_data
            
            # Save to file
            data_file = self.base_dir / 'financial' / 'weekly_financial.json'
            data_file.parent.mkdir(exist_ok=True)
            
            with open(data_file, 'w') as f:
                json.dump(self.financial_data, f, indent=2)
            
            # Update quarterly and yearly summaries silently
            self.update_quarterly_summary()
            self.update_yearly_summary()
            
            # Show visual indicator
            self.show_save_indicator(self.financial_save_indicator, f"✓ Saved Week {week_num}")
            
            # Show brief status in console
            print(f"✓ Auto-saved Week {week_num}")
            
        except Exception as e:
            print(f"Auto-save error: {str(e)}")
    
    def export_financial_to_csv(self):
        """Export all financial data to CSV file"""
        try:
            import csv
            from datetime import datetime
            
            # Ask user where to save
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile=f"financial_data_{datetime.now().strftime('%Y%m%d')}.csv"
            )
            
            if not filename:
                return  # User cancelled
            
            # Load all financial data
            weekly_data = self.load_financial_spreadsheet()
            
            # Create CSV
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Header row
                writer.writerow([
                    'Week', 
                    'Project Income', 'Service Revenue', 'Consulting', 'Other Income', 'Total Revenue',
                    'Operating Costs', 'Marketing', 'Supplies', 'Vehicle', 'Utilities', 
                    'Rent/Lease', 'Insurance', 'Professional Services', 'Other Expenses', 'Total Expenses',
                    'Income Tax', 'Sales Tax', 'Property Tax', 'Other Taxes', 'Total Taxes',
                    'Net Profit/Loss'
                ])
                
                # Sort weeks numerically
                sorted_weeks = sorted(weekly_data.keys(), key=lambda x: int(x))
                
                # Data rows
                for week_num in sorted_weeks:
                    week_data = weekly_data[week_num]
                    
                    # Revenue
                    project_income = float(week_data.get('revenue_project_income', 0) or 0)
                    service_revenue = float(week_data.get('revenue_service_revenue', 0) or 0)
                    consulting = float(week_data.get('revenue_consulting', 0) or 0)
                    other_income = float(week_data.get('revenue_other_income', 0) or 0)
                    total_revenue = project_income + service_revenue + consulting + other_income
                    
                    # Expenses
                    operating = float(week_data.get('expenses_operating_costs', 0) or 0)
                    marketing = float(week_data.get('expenses_marketing_and_advertising', 0) or 0)
                    supplies = float(week_data.get('expenses_supplies_and_materials', 0) or 0)
                    vehicle = float(week_data.get('expenses_vehicle_costs', 0) or 0)
                    utilities = float(week_data.get('expenses_utilities', 0) or 0)
                    rent = float(week_data.get('expenses_rent_lease', 0) or 0)
                    insurance = float(week_data.get('expenses_insurance', 0) or 0)
                    professional = float(week_data.get('expenses_professional_services', 0) or 0)
                    other_exp = float(week_data.get('expenses_other_expenses', 0) or 0)
                    total_expenses = operating + marketing + supplies + vehicle + utilities + rent + insurance + professional + other_exp
                    
                    # Taxes
                    income_tax = float(week_data.get('taxes_income_tax', 0) or 0)
                    sales_tax = float(week_data.get('taxes_sales_tax', 0) or 0)
                    property_tax = float(week_data.get('taxes_property_tax', 0) or 0)
                    other_tax = float(week_data.get('taxes_other_taxes', 0) or 0)
                    total_taxes = income_tax + sales_tax + property_tax + other_tax
                    
                    # Net
                    net = total_revenue - total_expenses - total_taxes
                    
                    writer.writerow([
                        f'Week {week_num}',
                        project_income, service_revenue, consulting, other_income, total_revenue,
                        operating, marketing, supplies, vehicle, utilities, rent, insurance, professional, other_exp, total_expenses,
                        income_tax, sales_tax, property_tax, other_tax, total_taxes,
                        net
                    ])
            
            messagebox.showinfo("Success", f"Financial data exported to:\n{filename}")
            print(f"✓ Exported financial data to {filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not export data: {str(e)}")
            print(f"Export error: {str(e)}")
    
    def load_financial_spreadsheet(self):
        """Load financial spreadsheet data from JSON"""
        data_file = self.base_dir / 'financial' / 'weekly_financial.json'
        
        # Check if new format exists
        if data_file.exists():
            with open(data_file, 'r') as f:
                return json.load(f)
        
        # Check for old format and migrate
        old_file = self.base_dir / 'financial' / 'financial_data.json'
        if old_file.exists():
            print("Migrating old financial data to weekly format...")
            with open(old_file, 'r') as f:
                old_data = json.load(f)
            
            # Put old data into current week
            current_week = str(datetime.now().isocalendar()[1])
            migrated_data = {current_week: old_data}
            
            # Save in new format
            data_file.parent.mkdir(exist_ok=True)
            with open(data_file, 'w') as f:
                json.dump(migrated_data, f, indent=2)
            
            return migrated_data
        
        return {}
    
    def load_week_data(self):
        """Load data for selected week"""
        week_num = self.week_var.get().replace("Week ", "")
        if week_num in self.financial_data:
            week_data = self.financial_data[week_num]
            for key, entry in self.financial_entries.items():
                entry.delete(0, tk.END)
                entry.insert(0, week_data.get(key, "0.00"))
        else:
            # Clear all fields for new week
            for entry in self.financial_entries.values():
                entry.delete(0, tk.END)
                entry.insert(0, "0.00")
        self.update_weekly_totals()
        
        # Refresh summaries
        self.update_quarterly_summary()
        self.update_yearly_summary()
    
    def save_week_data(self):
        """Save current week data and update summaries"""
        try:
            week_num = self.week_var.get().replace("Week ", "")
            week_data = {}
            
            print(f"DEBUG: Saving data for Week {week_num}")
            print(f"DEBUG: Number of entries to save: {len(self.financial_entries)}")
            
            for key, entry in self.financial_entries.items():
                value = entry.get()
                week_data[key] = value
                print(f"DEBUG: {key} = {value}")
            
            self.financial_data[week_num] = week_data
            
            # Save to file
            data_file = self.base_dir / 'financial' / 'weekly_financial.json'
            data_file.parent.mkdir(exist_ok=True)
            
            print(f"DEBUG: Saving to {data_file}")
            
            with open(data_file, 'w') as f:
                json.dump(self.financial_data, f, indent=2)
            
            print("DEBUG: File saved successfully")
            
            # Update quarterly and yearly summaries
            self.update_quarterly_summary()
            self.update_yearly_summary()
            
            messagebox.showinfo("Success", f"Week {week_num} data saved! Go to Dashboard to see updated totals.")
        except Exception as e:
            print(f"DEBUG ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Could not save data: {str(e)}")
    
    def update_quarterly_summary(self):
        """Calculate and display quarterly summaries"""
        try:
            # Group weeks into quarters (13 weeks each)
            quarters = {1: [], 2: [], 3: [], 4: []}
            
            for week_str, week_data in self.financial_data.items():
                week_num = int(week_str)
                if week_num <= 13:
                    quarter = 1
                elif week_num <= 26:
                    quarter = 2
                elif week_num <= 39:
                    quarter = 3
                else:
                    quarter = 4
                quarters[quarter].append(week_data)
            
            # Calculate totals for each quarter
            summary_text = ""
            for q_num, q_weeks in quarters.items():
                if not q_weeks:
                    continue
                    
                q_revenue = 0
                q_expenses = 0
                q_taxes = 0
                
                for week in q_weeks:
                    for key, value in week.items():
                        try:
                            if key.startswith('revenue_'):
                                q_revenue += float(value)
                            elif key.startswith('expenses_'):
                                q_expenses += float(value)
                            elif key.startswith('taxes_'):
                                q_taxes += float(value)
                        except:
                            pass
                
                q_net = q_revenue - q_expenses - q_taxes
                
                summary_text += f"QUARTER {q_num} ({len(q_weeks)} weeks entered)\n"
                summary_text += f"  Revenue:  ${q_revenue:,.2f}\n"
                summary_text += f"  Expenses: ${q_expenses:,.2f}\n"
                summary_text += f"  Taxes:    ${q_taxes:,.2f}\n"
                summary_text += f"  Net:      ${q_net:,.2f}\n\n"
            
            if not summary_text:
                summary_text = "No weekly data entered yet. Enter data in the weekly sheet above."
            
            # Update display
            self.quarterly_text.config(state='normal')
            self.quarterly_text.delete('1.0', 'end')
            self.quarterly_text.insert('1.0', summary_text)
            self.quarterly_text.config(state='disabled')
            
        except Exception as e:
            print(f"Error updating quarterly summary: {e}")
    
    def update_yearly_summary(self):
        """Calculate and display yearly summary"""
        try:
            total_revenue = 0
            total_expenses = 0
            total_taxes = 0
            weeks_entered = len(self.financial_data)
            
            for week_data in self.financial_data.values():
                for key, value in week_data.items():
                    try:
                        if key.startswith('revenue_'):
                            total_revenue += float(value)
                        elif key.startswith('expenses_'):
                            total_expenses += float(value)
                        elif key.startswith('taxes_'):
                            total_taxes += float(value)
                    except:
                        pass
            
            total_net = total_revenue - total_expenses - total_taxes
            
            summary_text = f"YEAR TO DATE SUMMARY ({weeks_entered} weeks tracked)\n\n"
            summary_text += f"Total Revenue:  ${total_revenue:,.2f}\n"
            summary_text += f"Total Expenses: ${total_expenses:,.2f}\n"
            summary_text += f"Total Taxes:    ${total_taxes:,.2f}\n"
            summary_text += f"{'='*40}\n"
            summary_text += f"Net Profit/Loss: ${total_net:,.2f}\n\n"
            
            if weeks_entered > 0:
                avg_weekly = total_net / weeks_entered
                summary_text += f"Average Weekly Profit: ${avg_weekly:,.2f}\n"
                projected_yearly = avg_weekly * 52
                summary_text += f"Projected Yearly (52 weeks): ${projected_yearly:,.2f}\n"
            
            # Update display
            self.yearly_text.config(state='normal')
            self.yearly_text.delete('1.0', 'end')
            self.yearly_text.insert('1.0', summary_text)
            self.yearly_text.config(state='disabled')
            
        except Exception as e:
            print(f"Error updating yearly summary: {e}")
    
    def create_financial_section(self, parent, title, row, fields):
        """Create a financial input section"""
        # Section frame
        section = tk.Frame(parent, bg=self.colors['card_bg'], relief='solid', borderwidth=2, highlightbackground=self.colors['gold'], highlightthickness=1)
        section.grid(row=row, column=0, pady=20, padx=40, sticky='ew')
        
        # Title
        title_label = tk.Label(
            section,
            text=title,
            font=('Trajan Pro', 16, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['gold']
        )
        title_label.pack(anchor='w', padx=20, pady=(15, 10))
        
        # Input fields
        for label_text, field_key in fields:
            field_frame = tk.Frame(section, bg=self.colors['card_bg'])
            field_frame.pack(fill='x', padx=20, pady=8)
            
            label = tk.Label(
                field_frame,
                text=f"{label_text}:",
                font=('Georgia', 12),
                bg=self.colors['card_bg'],
                fg=self.colors['text_light'],
                width=20,
                anchor='w'
            )
            label.pack(side='left')
            
            entry = tk.Entry(
                field_frame,
                font=('Georgia', 12),
                bg=self.colors['content_bg'],
                fg=self.colors['text_light'],
                insertbackground=self.colors['gold'],
                relief='solid',
                borderwidth=1,
                width=15
            )
            entry.insert(0, self.financial_data.get(field_key, '0'))
            entry.pack(side='left', padx=10)
            
            # Add context menu for copy/paste
            self.add_entry_context_menu(entry)
            
            # Bind to auto-calculate on change
            entry.bind('<KeyRelease>', lambda e: self.update_totals())
            
            # Store reference
            if not hasattr(self, 'financial_entries'):
                self.financial_entries = {}
            self.financial_entries[field_key] = entry
        
        # Bottom padding
        tk.Label(section, text="", bg=self.colors['card_bg']).pack(pady=5)
    
    def create_totals_section(self, parent, row):
        """Create read-only totals section"""
        # Section frame
        section = tk.Frame(parent, bg=self.colors['navy'], relief='solid', borderwidth=3, highlightbackground=self.colors['gold'], highlightthickness=2)
        section.grid(row=row, column=0, pady=20, padx=40, sticky='ew')
        
        # Title
        title_label = tk.Label(
            section,
            text="SUMMARY",
            font=('Trajan Pro', 16, 'bold'),
            bg=self.colors['navy'],
            fg=self.colors['gold']
        )
        title_label.pack(anchor='w', padx=20, pady=(15, 10))
        
        # Total Revenue
        self.total_revenue_label = tk.Label(
            section,
            text="Total Revenue: $0.00",
            font=('Georgia', 13, 'bold'),
            bg=self.colors['navy'],
            fg=self.colors['text_light']
        )
        self.total_revenue_label.pack(anchor='w', padx=20, pady=5)
        
        # Total Expenses
        self.total_expenses_label = tk.Label(
            section,
            text="Total Expenses: $0.00",
            font=('Georgia', 13, 'bold'),
            bg=self.colors['navy'],
            fg=self.colors['text_light']
        )
        self.total_expenses_label.pack(anchor='w', padx=20, pady=5)
        
        # Divider
        tk.Frame(section, bg=self.colors['gold'], height=2).pack(fill='x', padx=20, pady=10)
        
        # Net Profit/Loss
        self.net_profit_label = tk.Label(
            section,
            text="Net Profit/Loss: $0.00",
            font=('Georgia', 15, 'bold'),
            bg=self.colors['navy'],
            fg=self.colors['olive_green']
        )
        self.net_profit_label.pack(anchor='w', padx=20, pady=5)
        
        # Current Capital
        self.current_capital_label = tk.Label(
            section,
            text="Current Capital: $1,000.00",
            font=('Georgia', 15, 'bold'),
            bg=self.colors['navy'],
            fg=self.colors['gold']
        )
        self.current_capital_label.pack(anchor='w', padx=20, pady=(5, 15))
        
        # Initial calculation
        self.update_totals()
    
    def update_totals(self):
        """Auto-calculate and update all totals"""
        try:
            # Calculate total revenue
            revenue_fields = ['project_income', 'service_revenue', 'other_income']
            total_revenue = sum(float(self.financial_entries[key].get() or 0) for key in revenue_fields)
            
            # Calculate total expenses
            expense_fields = ['operating_costs', 'marketing', 'supplies', 'vehicle_costs', 'other_expenses']
            total_expenses = sum(float(self.financial_entries[key].get() or 0) for key in expense_fields)
            
            # Calculate net profit/loss
            net_profit = total_revenue - total_expenses
            
            # Starting capital (can be adjusted)
            starting_capital = 1000.00
            current_capital = starting_capital + net_profit
            
            # Update labels
            self.total_revenue_label.config(text=f"Total Revenue: ${total_revenue:,.2f}")
            self.total_expenses_label.config(text=f"Total Expenses: ${total_expenses:,.2f}")
            
            # Color code profit/loss
            profit_color = self.colors['olive_green'] if net_profit >= 0 else self.colors['urgent_red']
            self.net_profit_label.config(
                text=f"Net Profit/Loss: ${net_profit:,.2f}",
                fg=profit_color
            )
            
            # Color code capital
            capital_color = self.colors['gold'] if current_capital >= 1000 else self.colors['warning_gold']
            if current_capital < 500:
                capital_color = self.colors['urgent_red']
            
            self.current_capital_label.config(
                text=f"Current Capital: ${current_capital:,.2f}",
                fg=capital_color
            )
            
        except ValueError:
            # If invalid number entered, ignore
            pass
    
    def load_financial_data(self):
        """Load financial data from JSON file"""
        data_file = self.base_dir / 'financial' / 'financial_data.json'
        if data_file.exists():
            with open(data_file, 'r') as f:
                return json.load(f)
        return {}
    
    def save_financial_data(self):
        """Save financial data to JSON file"""
        try:
            data = {}
            for key, entry in self.financial_entries.items():
                data[key] = entry.get()
            
            data_file = self.base_dir / 'financial' / 'financial_data.json'
            with open(data_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            print("Financial data saved successfully!")
            messagebox.showinfo("Success", "Financial data saved!")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save financial data: {str(e)}")
    
    def show_operations(self):
        """Display operations section with tabs for Employees, Charities, Inventory, Assets"""
        self.clear_screen()
        self.current_section = 'operations'
        self.create_header("⚙️ OPERATIONS")
        
        # Create notebook for tabs
        style = ttk.Style()
        style.theme_use('default')
        style.configure('Operations.TNotebook', background=self.colors['bg'], borderwidth=0)
        style.configure('Operations.TNotebook.Tab', 
                       background=self.colors['card_bg'],
                       foreground=self.colors['text_light'],
                       padding=[20, 10],
                       font=('Georgia', 11))
        style.map('Operations.TNotebook.Tab',
                 background=[('selected', self.colors['gold'])],
                 foreground=[('selected', self.colors['navy'])])
        
        notebook = ttk.Notebook(self.main_container, style='Operations.TNotebook')
        notebook.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Employees Tab
        employees_tab = tk.Frame(notebook, bg=self.colors['bg'])
        notebook.add(employees_tab, text='� Employees')
        self.create_employees_tab(employees_tab)
        
        # Charities Tab
        charities_tab = tk.Frame(notebook, bg=self.colors['bg'])
        notebook.add(charities_tab, text='❤️ Charities')
        self.create_charities_tab(charities_tab)
        
        # Inventory Tab
        inventory_tab = tk.Frame(notebook, bg=self.colors['bg'])
        notebook.add(inventory_tab, text='� Inventory')
        self.create_inventory_tab(inventory_tab)
        
        # Assets Tab
        assets_tab = tk.Frame(notebook, bg=self.colors['bg'])
        notebook.add(assets_tab, text='🚗 Assets')
        self.create_assets_tab(assets_tab)
        
        # Documents Tab
        documents_tab = tk.Frame(notebook, bg=self.colors['bg'])
        notebook.add(documents_tab, text='📄 Documents')
        self.create_documents_tab(documents_tab)
        
        # Revenue/Expense Tab
        revenue_tab = tk.Frame(notebook, bg=self.colors['bg'])
        notebook.add(revenue_tab, text='💰 Revenue/Expense')
        self.create_revenue_expense_tab(revenue_tab)
        
        # Goals Tab
        goals_tab = tk.Frame(notebook, bg=self.colors['bg'])
        notebook.add(goals_tab, text='🎯 Goals')
        self.create_goal_tracking_tab(goals_tab)
    
    def create_documents_tab(self, parent):
        """Create the documents management tab content"""
        # Load documents
        self.documents = self.load_documents()
        
        # Top bar with search, filters, and add button
        top_bar = tk.Frame(parent, bg=self.colors['bg'])
        top_bar.pack(fill='x', padx=20, pady=15)
        
        # Search bar
        search_frame = tk.Frame(top_bar, bg=self.colors['bg'])
        search_frame.pack(side='left', fill='x', expand=True, padx=(0, 20))
        
        tk.Label(
            search_frame,
            text="🔍 Search:",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(side='left', padx=(0, 10))
        
        self.document_search_var = tk.StringVar()
        self.document_search_var.trace('w', lambda *args: self.filter_documents())
        
        search_entry = tk.Entry(
            search_frame,
            textvariable=self.document_search_var,
            font=('Georgia', 11),
            bg=self.colors['content_bg'],
            fg=self.colors['text_light'],
            insertbackground=self.colors['gold'],
            width=30
        )
        search_entry.pack(side='left', fill='x', expand=True)
        self.add_entry_context_menu(search_entry)
        
        # Filter by category
        filter_frame = tk.Frame(top_bar, bg=self.colors['bg'])
        filter_frame.pack(side='left', padx=(0, 20))
        
        tk.Label(
            filter_frame,
            text="Category:",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(side='left', padx=(0, 10))
        
        self.document_filter = tk.StringVar(value="All")
        categories = ["All", "Contract", "Report", "Presentation", "Legal", "Financial", "Strategic"]
        
        filter_dropdown = ttk.Combobox(
            filter_frame,
            textvariable=self.document_filter,
            values=categories,
            state='readonly',
            width=12
        )
        filter_dropdown.pack(side='left')
        filter_dropdown.bind('<<ComboboxSelected>>', lambda e: self.filter_documents())
        
        # Open documents folder button
        tk.Button(
            top_bar,
            text="📁 Open Folder",
            font=('Georgia', 11),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            relief='flat',
            padx=15,
            pady=8,
            cursor='hand2',
            command=self.open_documents_folder
        ).pack(side='right', padx=(0, 10))
        
        # Add document button
        tk.Button(
            top_bar,
            text="➕ Add Document",
            font=('Georgia', 12, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=self.add_new_document
        ).pack(side='right')
        
        # Scrollable document list
        list_container = tk.Frame(parent, bg=self.colors['bg'])
        list_container.pack(fill='both', expand=True, padx=20, pady=10)
        
        canvas = tk.Canvas(list_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
        self.document_list_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        self.document_list_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.document_list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Display documents
        self.display_documents()
    
    def create_revenue_expense_tab(self, parent):
        """Create the revenue/expense tracker tab content"""
        # Load transactions
        self.transactions = self.load_transactions()
        
        # Top bar with filters and add button
        top_bar = tk.Frame(parent, bg=self.colors['bg'])
        top_bar.pack(fill='x', padx=20, pady=15)
        
        # Filter by type
        filter_frame = tk.Frame(top_bar, bg=self.colors['bg'])
        filter_frame.pack(side='left')
        
        tk.Label(
            filter_frame,
            text="Show:",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(side='left', padx=(0, 10))
        
        self.transaction_filter = tk.StringVar(value="All")
        filters = ["All", "Revenue", "Expense"]
        
        for filter_name in filters:
            tk.Radiobutton(
                filter_frame,
                text=filter_name,
                variable=self.transaction_filter,
                value=filter_name,
                font=('Georgia', 10),
                bg=self.colors['bg'],
                fg=self.colors['text_light'],
                selectcolor=self.colors['card_bg'],
                activebackground=self.colors['bg'],
                activeforeground=self.colors['gold'],
                command=self.filter_transactions
            ).pack(side='left', padx=5)
        
        # Category filter
        tk.Label(
            filter_frame,
            text="Category:",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(side='left', padx=(20, 10))
        
        self.transaction_category_filter = tk.StringVar(value="All")
        categories = ["All", "Sales", "Investments", "Operations", "Marketing", "Payroll", "Legal", "Other"]
        
        category_dropdown = ttk.Combobox(
            filter_frame,
            textvariable=self.transaction_category_filter,
            values=categories,
            state='readonly',
            width=12
        )
        category_dropdown.pack(side='left')
        category_dropdown.bind('<<ComboboxSelected>>', lambda e: self.filter_transactions())
        
        # Summary stats
        summary_frame = tk.Frame(top_bar, bg=self.colors['bg'])
        summary_frame.pack(side='left', padx=(30, 0))
        
        self.revenue_label = tk.Label(
            summary_frame,
            text="Revenue: $0",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['olive_green']
        )
        self.revenue_label.pack(side='left', padx=10)
        
        self.expense_label = tk.Label(
            summary_frame,
            text="Expenses: $0",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['urgent_red']
        )
        self.expense_label.pack(side='left', padx=10)
        
        self.profit_label = tk.Label(
            summary_frame,
            text="Net: $0",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        )
        self.profit_label.pack(side='left', padx=10)
        
        # Add transaction button
        tk.Button(
            top_bar,
            text="➕ Add Transaction",
            font=('Georgia', 12, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=self.add_new_transaction
        ).pack(side='right')
        
        # Scrollable transaction list
        list_container = tk.Frame(parent, bg=self.colors['bg'])
        list_container.pack(fill='both', expand=True, padx=20, pady=10)
        
        canvas = tk.Canvas(list_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
        self.transaction_list_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        self.transaction_list_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.transaction_list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Display transactions
        self.display_transactions()
    
    def create_goal_tracking_tab(self, parent):
        """Create the goal tracking tab content"""
        # Load goals
        self.tracked_goals = self.load_tracked_goals()
        
        # Top bar with filter and add button
        top_bar = tk.Frame(parent, bg=self.colors['bg'])
        top_bar.pack(fill='x', padx=20, pady=15)
        
        # Filter by status
        filter_frame = tk.Frame(top_bar, bg=self.colors['bg'])
        filter_frame.pack(side='left')
        
        tk.Label(
            filter_frame,
            text="Status:",
            font=('Georgia', 11, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(side='left', padx=(0, 10))
        
        self.goal_status_filter = tk.StringVar(value="All")
        statuses = ["All", "Not Started", "In Progress", "Completed", "On Hold"]
        
        for status in statuses:
            tk.Radiobutton(
                filter_frame,
                text=status,
                variable=self.goal_status_filter,
                value=status,
                font=('Georgia', 10),
                bg=self.colors['bg'],
                fg=self.colors['text_light'],
                selectcolor=self.colors['card_bg'],
                activebackground=self.colors['bg'],
                activeforeground=self.colors['gold'],
                command=self.filter_goals
            ).pack(side='left', padx=5)
        
        # Add goal button
        tk.Button(
            top_bar,
            text="➕ Add Goal",
            font=('Georgia', 12, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=self.add_new_goal
        ).pack(side='right')
        
        # Scrollable goal list
        list_container = tk.Frame(parent, bg=self.colors['bg'])
        list_container.pack(fill='both', expand=True, padx=20, pady=10)
        
        canvas = tk.Canvas(list_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
        self.goal_list_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        self.goal_list_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.goal_list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Display goals
        self.display_goals()
    
    def show_section_with_files(self, title, files):
        """Generic section view with file tabs"""
        self.clear_screen()
        self.create_header(title)
        
        # Create notebook for tabs
        style = ttk.Style()
        style.theme_use('default')
        style.configure('TNotebook', background=self.colors['bg'], borderwidth=0)
        style.configure('TNotebook.Tab', 
                       background=self.colors['cream'],
                       foreground=self.colors['navy'],
                       padding=[20, 10],
                       font=('Georgia', 11, 'bold'))
        style.map('TNotebook.Tab',
                 background=[('selected', self.colors['gold'])],
                 foreground=[('selected', self.colors['navy'])])
        
        notebook = ttk.Notebook(self.main_container)
        notebook.pack(fill='both', expand=True, padx=20, pady=20)
        
        for file_name, folder, file_path in files:
            tab_frame = tk.Frame(notebook, bg=self.colors['bg'])
            notebook.add(tab_frame, text=file_name)
            
            # Load and display file content
            full_path = self.base_dir / folder / file_path
            self.display_file_content(tab_frame, full_path)
    
    def display_file_content(self, parent, file_path):
        """Display file content (markdown or CSV)"""
        if not file_path.exists():
            label = tk.Label(
                parent,
                text=f"File not found: {file_path}",
                font=('Georgia', 12),
                bg=self.colors['bg'],
                fg=self.colors['urgent_red']
            )
            label.pack(padx=20, pady=20)
            return
        
        if file_path.suffix == '.md':
            self.display_markdown(parent, file_path)
        elif file_path.suffix == '.csv':
            self.display_csv(parent, file_path)
    
    def display_markdown(self, parent, file_path):
        """Display markdown file with formatting and edit capability"""
        # Create container frame
        container = tk.Frame(parent, bg=self.colors['bg'])
        container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Create scrollable text widget
        text_widget = scrolledtext.ScrolledText(
            container,
            wrap=tk.WORD,
            font=('Consolas', 10),  # Monospace for better formatting
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            padx=30,
            pady=30,
            relief='flat',
            insertbackground=self.colors['gold'],
            spacing1=5,
            spacing3=5
        )
        text_widget.pack(fill='both', expand=True)
        
        # Add right-click context menu for copy/paste
        self.add_text_context_menu(text_widget)
        
        # Read content
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Store original for saving
        text_widget.original_content = content
        
        # Process and insert formatted content
        self.insert_formatted_markdown(text_widget, content)
        
        # Store for universal save
        self.save_context['markdown_widget'] = text_widget
        self.save_context['markdown_path'] = file_path
    
    def insert_formatted_markdown(self, text_widget, content):
        """Insert markdown with formatting, removing markdown syntax"""
        lines = content.split('\n')
        in_code_block = False
        
        for i, line in enumerate(lines):
            # Handle code blocks
            if line.strip().startswith('```'):
                in_code_block = not in_code_block
                continue  # Skip the ``` markers
            
            if in_code_block:
                text_widget.insert('end', line + '\n', 'code_block')
                continue
            
            # Process markdown syntax
            if line.startswith('### '):
                text_widget.insert('end', line[4:] + '\n', 'h3')
            elif line.startswith('## '):
                text_widget.insert('end', line[3:] + '\n', 'h2')
            elif line.startswith('# '):
                text_widget.insert('end', line[2:] + '\n', 'h1')
            elif line.strip() == '---':
                text_widget.insert('end', '─' * 80 + '\n', 'divider')
            elif '|' in line and line.strip().startswith('|'):
                if i+1 < len(lines) and '---' in lines[i+1]:
                    text_widget.insert('end', line + '\n', 'table_header')
                elif '---' in line:
                    continue  # Skip divider row
                else:
                    text_widget.insert('end', line + '\n', 'table_row')
            elif '**' in line:
                display = line.replace('**', '')
                text_widget.insert('end', display + '\n', 'bold')
            elif '- [x]' in line or '- [ ]' in line:
                text_widget.insert('end', line + '\n', 'checkbox')
            else:
                text_widget.insert('end', line + '\n', 'normal')
        
        # Configure tags
        text_widget.tag_configure('h1', font=('Trajan Pro', 22, 'bold'), foreground=self.colors['gold'], spacing3=15, spacing1=15)
        text_widget.tag_configure('h2', font=('Georgia', 17, 'bold'), foreground=self.colors['gold'], spacing3=12, spacing1=10)
        text_widget.tag_configure('h3', font=('Georgia', 14, 'bold'), foreground=self.colors['warning_gold'], spacing3=8, spacing1=8)
        text_widget.tag_configure('code_block', font=('Consolas', 10), foreground=self.colors['gold'], background=self.colors['navy'])
        text_widget.tag_configure('table_header', font=('Georgia', 11, 'bold'), foreground=self.colors['gold'])
        text_widget.tag_configure('table_row', font=('Consolas', 10), foreground=self.colors['text_light'])
        text_widget.tag_configure('divider', foreground=self.colors['gold'])
        text_widget.tag_configure('checkbox', foreground=self.colors['olive_green'], font=('Georgia', 11))
        text_widget.tag_configure('bold', font=('Georgia', 11, 'bold'), foreground=self.colors['text_light'])
        text_widget.tag_configure('normal', font=('Georgia', 11), foreground=self.colors['text_light'])
    
    def format_markdown_advanced(self, text_widget, content):
        """Apply advanced formatting to markdown text"""
        lines = content.split('\n')
        in_code_block = False
        in_table = False
        
        for i, line in enumerate(lines):
            line_start = f"{i+1}.0"
            line_end = f"{i+1}.end"
            
            # Code blocks
            if line.strip().startswith('```'):
                in_code_block = not in_code_block
                # Hide the ``` markers
                text_widget.delete(line_start, line_end)
                continue
            
            if in_code_block:
                text_widget.tag_add('code_block', line_start, line_end)
                continue
            
            # Headers - remove # symbols and format
            if line.startswith('### '):
                # Remove ### and format
                text_widget.delete(line_start, f"{line_start}+4c")
                text_widget.tag_add('h3', line_start, line_end)
            elif line.startswith('## '):
                # Remove ## and format
                text_widget.delete(line_start, f"{line_start}+3c")
                text_widget.tag_add('h2', line_start, line_end)
            elif line.startswith('# '):
                # Remove # and format
                text_widget.delete(line_start, f"{line_start}+2c")
                text_widget.tag_add('h1', line_start, line_end)
            # Divider
            elif line.strip().startswith('---'):
                text_widget.tag_add('divider', line_start, line_end)
            # Tables
            elif '|' in line and line.strip().startswith('|'):
                if '---' in line:
                    in_table = True
                    text_widget.tag_add('divider', line_start, line_end)
                elif in_table or (i > 0 and '|' in lines[i-1]):
                    # Check if header row
                    if i > 0 and i+1 < len(lines) and '---' in lines[i+1]:
                        text_widget.tag_add('table_header', line_start, line_end)
                    else:
                        text_widget.tag_add('table_row', line_start, line_end)
            # Checkboxes
            elif '[x]' in line or '[ ]' in line:
                text_widget.tag_add('checkbox', line_start, line_end)
            # Bold text with **
            elif '**' in line:
                text_widget.tag_add('bold', line_start, line_end)
            else:
                # Reset table flag if not a table line
                if not ('|' in line):
                    in_table = False
                text_widget.tag_add('normal', line_start, line_end)
    
    def save_markdown(self, file_path, text_widget):
        """Save edited markdown content back to file"""
        try:
            content = text_widget.get('1.0', 'end-1c')
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Saved changes to {file_path.name}")
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save markdown: {str(e)}")
    
    def display_csv(self, parent, file_path):
        """Display CSV file as editable table"""
        # Create frame for table
        table_frame = tk.Frame(parent, bg=self.colors['bg'])
        table_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Add scrollbars
        v_scroll = tk.Scrollbar(table_frame, orient='vertical')
        h_scroll = tk.Scrollbar(table_frame, orient='horizontal')
        
        # Create canvas for table
        canvas = tk.Canvas(
            table_frame,
            bg=self.colors['card_bg'],
            yscrollcommand=v_scroll.set,
            xscrollcommand=h_scroll.set
        )
        
        v_scroll.config(command=canvas.yview)
        h_scroll.config(command=canvas.xview)
        
        v_scroll.pack(side='right', fill='y')
        h_scroll.pack(side='bottom', fill='x')
        canvas.pack(side='left', fill='both', expand=True)
        
        # Frame inside canvas for table
        inner_frame = tk.Frame(canvas, bg=self.colors['card_bg'])
        canvas.create_window((0, 0), window=inner_frame, anchor='nw')
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                rows = list(reader)
            
            if not rows:
                label = tk.Label(
                    inner_frame,
                    text="Empty CSV file",
                    font=('Georgia', 12),
                    bg=self.colors['card_bg'],
                    fg=self.colors['text_light']
                )
                label.pack(padx=20, pady=20)
                return
            
            # Store entries for editing
            self.csv_entries = []
            
            # Create table with editable cells
            for r, row in enumerate(rows):
                row_entries = []
                for c, cell in enumerate(row):
                    is_header = (r == 0)
                    cell_bg = self.colors['navy'] if is_header else self.colors['content_bg']
                    cell_fg = self.colors['gold'] if is_header else self.colors['text_light']
                    cell_font = ('Georgia', 11, 'bold') if is_header else ('Georgia', 10)
                    
                    if is_header:
                        # Headers are not editable
                        cell_label = tk.Label(
                            inner_frame,
                            text=cell,
                            font=cell_font,
                            bg=cell_bg,
                            fg=cell_fg,
                            borderwidth=1,
                            relief='solid',
                            padx=10,
                            pady=8,
                            anchor='w'
                        )
                        cell_label.grid(row=r, column=c, sticky='ew')
                        row_entries.append(None)
                    else:
                        # Data cells are editable
                        entry = tk.Entry(
                            inner_frame,
                            font=cell_font,
                            bg=cell_bg,
                            fg=cell_fg,
                            borderwidth=1,
                            relief='solid',
                            insertbackground=self.colors['gold']
                        )
                        entry.insert(0, cell)
                        entry.grid(row=r, column=c, sticky='ew', padx=1, pady=1)
                        
                        # Bind save on focus out or Enter key
                        entry.bind('<FocusOut>', lambda e, path=file_path: self.save_csv(path))
                        entry.bind('<Return>', lambda e, path=file_path: self.save_csv(path))
                        
                        row_entries.append(entry)
                
                self.csv_entries.append(row_entries)
            
            # Update scroll region
            inner_frame.update_idletasks()
            canvas.config(scrollregion=canvas.bbox('all'))
            
            # Add save button at bottom
            save_btn = tk.Button(
                parent,
                text="💾 Save Changes",
                font=('Georgia', 12, 'bold'),
                bg=self.colors['gold'],
                fg=self.colors['navy'],
                relief='flat',
                padx=20,
                pady=10,
                cursor='hand2',
                command=lambda: self.save_csv(file_path)
            )
            save_btn.pack(pady=10)
            
        except Exception as e:
            label = tk.Label(
                inner_frame,
                text=f"Error reading CSV: {str(e)}",
                font=('Georgia', 12),
                bg=self.colors['card_bg'],
                fg=self.colors['urgent_red']
            )
            label.pack(padx=20, pady=20)
    
    def save_csv(self, file_path):
        """Save edited CSV data back to file"""
        try:
            # Collect data from entries
            rows = []
            for row_entries in self.csv_entries:
                row_data = []
                for entry in row_entries:
                    if entry is None:
                        # This was a header, skip
                        continue
                    else:
                        row_data.append(entry.get())
                if row_data:
                    rows.append(row_data)
            
            # Read original headers
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader)
            
            # Write back to file
            with open(file_path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                writer.writerows(rows)
            
            # Show confirmation (optional)
            print(f"Saved changes to {file_path.name}")
            
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save CSV: {str(e)}")
    
    # ============================================================================
    # TASK MANAGEMENT FUNCTIONS
    # ============================================================================
    
    def load_tasks(self):
        """Load tasks from JSON"""
        task_file = self.base_dir / 'tasks' / 'tasks.json'
        
        if task_file.exists():
            try:
                with open(task_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_tasks(self):
        """Save tasks to JSON"""
        task_file = self.base_dir / 'tasks' / 'tasks.json'
        task_file.parent.mkdir(exist_ok=True)
        
        with open(task_file, 'w', encoding='utf-8') as f:
            json.dump(self.tasks, f, indent=2)
        
        print("✓ Saved tasks")
    
    def display_tasks(self):
        """Display all tasks in the list"""
        # Clear current display
        for widget in self.task_list_frame.winfo_children():
            widget.destroy()
        
        # Get filtered tasks
        filtered_tasks = self.get_filtered_tasks()
        
        if not filtered_tasks:
            tk.Label(
                self.task_list_frame,
                text="No tasks found. Click '➕ Add New Task' to create one!",
                font=('Georgia', 13),
                bg=self.colors['bg'],
                fg=self.colors['text_dark']
            ).pack(pady=50)
            return
        
        # Display each task
        for task in filtered_tasks:
            self.create_task_card(task)
    
    def create_task_card(self, task):
        """Create a task card widget"""
        # Task card
        card = tk.Frame(self.task_list_frame, bg=self.colors['card_bg'], relief='solid', borderwidth=1)
        card.pack(fill='x', pady=8, padx=10)
        
        # Inner padding
        inner = tk.Frame(card, bg=self.colors['card_bg'])
        inner.pack(fill='x', padx=20, pady=15)
        
        # Top row: checkbox, title, priority, edit/delete buttons
        top_row = tk.Frame(inner, bg=self.colors['card_bg'])
        top_row.pack(fill='x', pady=(0, 10))
        
        # Checkbox for status
        status_var = tk.BooleanVar(value=(task['status'] == 'Completed'))
        status_check = tk.Checkbutton(
            top_row,
            variable=status_var,
            bg=self.colors['card_bg'],
            activebackground=self.colors['card_bg'],
            command=lambda: self.toggle_task_status(task['id'], status_var.get())
        )
        status_check.pack(side='left', padx=(0, 10))
        
        # Title
        title_style = ('Georgia', 14, 'bold')
        if task['status'] == 'Completed':
            title_style = ('Georgia', 14, 'overstrike')
        
        tk.Label(
            top_row,
            text=task['title'],
            font=title_style,
            bg=self.colors['card_bg'],
            fg=self.colors['text_light']
        ).pack(side='left')
        
        # Priority badge
        priority_colors = {
            'High': self.colors['urgent_red'],
            'Medium': self.colors['warning_gold'],
            'Low': self.colors['olive_green']
        }
        
        tk.Label(
            top_row,
            text=task['priority'],
            font=('Georgia', 9, 'bold'),
            bg=priority_colors.get(task['priority'], self.colors['text_dark']),
            fg='white',
            padx=8,
            pady=2
        ).pack(side='left', padx=10)
        
        # Edit button
        tk.Button(
            top_row,
            text="✏️",
            font=('Georgia', 11),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=8,
            pady=2,
            cursor='hand2',
            command=lambda: self.edit_task(task['id'])
        ).pack(side='right', padx=2)
        
        # Delete button
        tk.Button(
            top_row,
            text="🗑️",
            font=('Georgia', 11),
            bg=self.colors['urgent_red'],
            fg='white',
            relief='flat',
            padx=8,
            pady=2,
            cursor='hand2',
            command=lambda: self.delete_task(task['id'])
        ).pack(side='right', padx=2)
        
        # Description
        if task.get('description'):
            tk.Label(
                inner,
                text=task['description'],
                font=('Georgia', 11),
                bg=self.colors['card_bg'],
                fg=self.colors['text_dark'],
                wraplength=800,
                justify='left'
            ).pack(anchor='w', pady=(0, 8))
        
        # Bottom row: status, due date, venture link
        bottom_row = tk.Frame(inner, bg=self.colors['card_bg'])
        bottom_row.pack(fill='x')
        
        # Status
        status_colors = {
            'Not Started': self.colors['text_dark'],
            'In Progress': self.colors['warning_gold'],
            'Completed': self.colors['olive_green']
        }
        
        tk.Label(
            bottom_row,
            text=f"Status: {task['status']}",
            font=('Georgia', 10),
            bg=self.colors['card_bg'],
            fg=status_colors.get(task['status'], self.colors['text_light'])
        ).pack(side='left', padx=(0, 20))
        
        # Due date
        if task.get('due_date'):
            from datetime import datetime
            try:
                due_date = datetime.strptime(task['due_date'], '%Y-%m-%d')
                today = datetime.now()
                is_overdue = due_date < today and task['status'] != 'Completed'
                
                due_color = self.colors['urgent_red'] if is_overdue else self.colors['text_light']
                due_text = f"Due: {task['due_date']}"
                if is_overdue:
                    due_text += " ⚠️ OVERDUE"
                
                tk.Label(
                    bottom_row,
                    text=due_text,
                    font=('Georgia', 10, 'bold' if is_overdue else 'normal'),
                    bg=self.colors['card_bg'],
                    fg=due_color
                ).pack(side='left', padx=(0, 20))
            except:
                pass
        
        # Venture link
        if task.get('venture'):
            tk.Label(
                bottom_row,
                text=f"📦 {task['venture']}",
                font=('Georgia', 10),
                bg=self.colors['card_bg'],
                fg=self.colors['gold']
            ).pack(side='left')
    
    def get_filtered_tasks(self):
        """Get tasks based on current filter"""
        filter_value = self.task_filter.get()
        
        if filter_value == "All":
            return self.tasks
        elif filter_value == "High Priority":
            return [t for t in self.tasks if t['priority'] == 'High']
        elif filter_value == "Overdue":
            from datetime import datetime
            today = datetime.now()
            return [t for t in self.tasks if t.get('due_date') and 
                   datetime.strptime(t['due_date'], '%Y-%m-%d') < today and 
                   t['status'] != 'Completed']
        else:
            return [t for t in self.tasks if t['status'] == filter_value]
    
    def filter_tasks(self):
        """Refresh task display with current filter"""
        self.display_tasks()
    
    def toggle_task_status(self, task_id, is_completed):
        """Toggle task completion status"""
        for task in self.tasks:
            if task['id'] == task_id:
                if is_completed:
                    task['status'] = 'Completed'
                else:
                    task['status'] = 'In Progress' if task['status'] == 'Completed' else task['status']
                break
        
        self.save_tasks()
        self.display_tasks()
    
    def add_new_task(self):
        """Open dialog to add a new task"""
        self.edit_task(None)  # None means new task
    
    def edit_task(self, task_id):
        """Open dialog to edit or create a task"""
        # Find task if editing
        task = None
        if task_id is not None:
            task = next((t for t in self.tasks if t['id'] == task_id), None)
        
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Task" if task else "New Task")
        dialog.geometry("600x650")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(
            dialog,
            text="Edit Task" if task else "Create New Task",
            font=('Georgia', 16, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(pady=20)
        
        # Form
        form_frame = tk.Frame(dialog, bg=self.colors['bg'])
        form_frame.pack(fill='both', expand=True, padx=40, pady=10)
        
        fields = {}
        
        # Title
        tk.Label(form_frame, text="Task Title:", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        title_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                              fg=self.colors['text_light'], insertbackground=self.colors['gold'])
        title_entry.insert(0, task['title'] if task else '')
        title_entry.pack(fill='x', pady=(0, 15))
        self.add_entry_context_menu(title_entry)
        fields['title'] = title_entry
        
        # Description
        tk.Label(form_frame, text="Description:", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        desc_text = tk.Text(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                           fg=self.colors['text_light'], insertbackground=self.colors['gold'],
                           height=4, wrap=tk.WORD)
        desc_text.insert('1.0', task.get('description', '') if task else '')
        desc_text.pack(fill='x', pady=(0, 15))
        self.add_text_context_menu(desc_text)
        fields['description'] = desc_text
        
        # Priority
        tk.Label(form_frame, text="Priority:", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        priority_var = tk.StringVar(value=task['priority'] if task else 'Medium')
        priority_frame = tk.Frame(form_frame, bg=self.colors['bg'])
        priority_frame.pack(anchor='w', pady=(0, 15))
        
        for priority in ['Low', 'Medium', 'High']:
            tk.Radiobutton(priority_frame, text=priority, variable=priority_var, value=priority,
                          font=('Georgia', 10), bg=self.colors['bg'], fg=self.colors['text_light'],
                          selectcolor=self.colors['card_bg']).pack(side='left', padx=(0, 10))
        
        fields['priority'] = priority_var
        
        # Status
        tk.Label(form_frame, text="Status:", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        status_var = tk.StringVar(value=task['status'] if task else 'Not Started')
        status_dropdown = ttk.Combobox(form_frame, textvariable=status_var,
                                      values=['Not Started', 'In Progress', 'Completed'],
                                      state='readonly', width=20)
        status_dropdown.pack(anchor='w', pady=(0, 15))
        fields['status'] = status_var
        
        # Due Date
        tk.Label(form_frame, text="Due Date (YYYY-MM-DD):", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        due_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                            fg=self.colors['text_light'], insertbackground=self.colors['gold'], width=20)
        due_entry.insert(0, task.get('due_date', '') if task else '')
        due_entry.pack(anchor='w', pady=(0, 15))
        self.add_entry_context_menu(due_entry)
        fields['due_date'] = due_entry
        
        # Venture Link
        tk.Label(form_frame, text="Link to Venture (optional):", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        venture_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                                fg=self.colors['text_light'], insertbackground=self.colors['gold'])
        venture_entry.insert(0, task.get('venture', '') if task else '')
        venture_entry.pack(fill='x', pady=(0, 15))
        self.add_entry_context_menu(venture_entry)
        fields['venture'] = venture_entry
        
        # Save function
        def save_task():
            import uuid
            
            task_data = {
                'id': task['id'] if task else str(uuid.uuid4()),
                'title': fields['title'].get().strip(),
                'description': fields['description'].get('1.0', 'end-1c').strip(),
                'priority': fields['priority'].get(),
                'status': fields['status'].get(),
                'due_date': fields['due_date'].get().strip(),
                'venture': fields['venture'].get().strip()
            }
            
            if not task_data['title']:
                messagebox.showerror("Error", "Task title is required!")
                return
            
            if task:
                # Update existing task
                for i, t in enumerate(self.tasks):
                    if t['id'] == task['id']:
                        self.tasks[i] = task_data
                        break
            else:
                # Add new task
                self.tasks.append(task_data)
            
            self.save_tasks()
            dialog.destroy()
            self.display_tasks()
            messagebox.showinfo("Success", "Task saved!")
        
        # Buttons
        btn_frame = tk.Frame(dialog, bg=self.colors['bg'])
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="💾 Save Task", font=('Georgia', 11, 'bold'),
                 bg=self.colors['gold'], fg=self.colors['navy'], relief='flat',
                 padx=20, pady=8, cursor='hand2', command=save_task).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="Cancel", font=('Georgia', 11), bg=self.colors['card_bg'],
                 fg=self.colors['text_light'], relief='flat', padx=20, pady=8,
                 cursor='hand2', command=dialog.destroy).pack(side='left', padx=5)
    
    def delete_task(self, task_id):
        """Delete a task"""
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this task?"):
            self.tasks = [t for t in self.tasks if t['id'] != task_id]
            self.save_tasks()
            self.display_tasks()
            messagebox.showinfo("Deleted", "Task deleted successfully!")
    
    # ============================================================================
    # CONTACT MANAGEMENT FUNCTIONS
    # ============================================================================
    
    def load_contacts(self):
        """Load contacts from JSON"""
        contact_file = self.base_dir / 'contacts' / 'contacts.json'
        
        if contact_file.exists():
            try:
                with open(contact_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_contacts(self):
        """Save contacts to JSON"""
        contact_file = self.base_dir / 'contacts' / 'contacts.json'
        contact_file.parent.mkdir(exist_ok=True)
        
        with open(contact_file, 'w', encoding='utf-8') as f:
            json.dump(self.contacts, f, indent=2)
        
        print("✓ Saved contacts")
    
    def display_contacts(self):
        """Display all contacts in the list"""
        # Clear current display
        for widget in self.contact_list_frame.winfo_children():
            widget.destroy()
        
        # Get filtered contacts
        filtered_contacts = self.get_filtered_contacts()
        
        if not filtered_contacts:
            tk.Label(
                self.contact_list_frame,
                text="No contacts found. Click '➕ Add New Contact' to create one!",
                font=('Georgia', 13),
                bg=self.colors['bg'],
                fg=self.colors['text_dark']
            ).pack(pady=50)
            return
        
        # Display each contact
        for contact in filtered_contacts:
            self.create_contact_card(contact)
    
    def create_contact_card(self, contact):
        """Create a contact card widget"""
        # Contact card
        card = tk.Frame(self.contact_list_frame, bg=self.colors['card_bg'], relief='solid', borderwidth=1)
        card.pack(fill='x', pady=8, padx=10)
        
        # Inner padding
        inner = tk.Frame(card, bg=self.colors['card_bg'])
        inner.pack(fill='x', padx=20, pady=15)
        
        # Top row: name, tag, edit/delete buttons
        top_row = tk.Frame(inner, bg=self.colors['card_bg'])
        top_row.pack(fill='x', pady=(0, 10))
        
        # Name
        tk.Label(
            top_row,
            text=contact['name'],
            font=('Georgia', 14, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light']
        ).pack(side='left')
        
        # Tag badges
        tag_colors = {
            'Client': self.colors['olive_green'],
            'Partner': self.colors['gold'],
            'Investor': self.colors['urgent_red'],
            'Vendor': self.colors['warning_gold'],
            'Team': self.colors['navy']
        }
        
        for tag in contact.get('tags', []):
            tk.Label(
                top_row,
                text=tag,
                font=('Georgia', 9, 'bold'),
                bg=tag_colors.get(tag, self.colors['text_dark']),
                fg='white',
                padx=8,
                pady=2
            ).pack(side='left', padx=(10, 0))
        
        # Edit button
        tk.Button(
            top_row,
            text="✏️",
            font=('Georgia', 11),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=8,
            pady=2,
            cursor='hand2',
            command=lambda: self.edit_contact(contact['id'])
        ).pack(side='right', padx=2)

        
        # Schedule Meeting button
        tk.Button(
            top_row,
            text="📅",
            font=('Georgia', 11),
            bg=self.colors['olive_green'],
            fg='white',
            relief='flat',
            padx=8,
            pady=2,
            cursor='hand2',
            command=lambda: self.quick_schedule_meeting(contact)
        ).pack(side='right', padx=2)
        
        # Delete button
        tk.Button(
            top_row,
            text="🗑️",
            font=('Georgia', 11),
            bg=self.colors['urgent_red'],
            fg='white',
            relief='flat',
            padx=8,
            pady=2,
            cursor='hand2',
            command=lambda: self.delete_contact(contact['id'])
        ).pack(side='right', padx=2)
        
        # Company and Role
        if contact.get('company') or contact.get('role'):
            company_role_text = []
            if contact.get('company'):
                company_role_text.append(contact['company'])
            if contact.get('role'):
                company_role_text.append(contact['role'])
            
            tk.Label(
                inner,
                text=" • ".join(company_role_text),
                font=('Georgia', 11),
                bg=self.colors['card_bg'],
                fg=self.colors['gold']
            ).pack(anchor='w', pady=(0, 8))
        
        # Contact info row
        info_row = tk.Frame(inner, bg=self.colors['card_bg'])
        info_row.pack(fill='x', pady=(0, 8))
        
        if contact.get('email'):
            tk.Label(
                info_row,
                text=f"📧 {contact['email']}",
                font=('Georgia', 10),
                bg=self.colors['card_bg'],
                fg=self.colors['text_light']
            ).pack(side='left', padx=(0, 20))
        
        if contact.get('phone'):
            tk.Label(
                info_row,
                text=f"📞 {contact['phone']}",
                font=('Georgia', 10),
                bg=self.colors['card_bg'],
                fg=self.colors['text_light']
            ).pack(side='left', padx=(0, 20))
        
        # Last contact date
        if contact.get('last_contact'):
            tk.Label(
                info_row,
                text=f"Last Contact: {contact['last_contact']}",
                font=('Georgia', 10),
                bg=self.colors['card_bg'],
                fg=self.colors['text_dark']
            ).pack(side='left')
        
        # Notes
        if contact.get('notes'):
            tk.Label(
                inner,
                text=contact['notes'],
                font=('Georgia', 10, 'italic'),
                bg=self.colors['card_bg'],
                fg=self.colors['text_dark'],
                wraplength=800,
                justify='left'
            ).pack(anchor='w')
    
    def get_filtered_contacts(self):
        """Get contacts based on current filter and search"""
        contacts = self.contacts
        
        # Apply tag filter
        filter_value = self.contact_filter.get()
        if filter_value != "All":
            contacts = [c for c in contacts if filter_value in c.get('tags', [])]
        
        # Apply search
        search_text = self.contact_search_var.get().lower()
        if search_text:
            contacts = [c for c in contacts if 
                       search_text in c.get('name', '').lower() or
                       search_text in c.get('company', '').lower() or
                       search_text in c.get('email', '').lower() or
                       search_text in c.get('notes', '').lower()]
        
        return contacts
    
    def filter_contacts(self):
        """Refresh contact display with current filter"""
        self.display_contacts()
    
    def add_new_contact(self):
        """Open dialog to add a new contact"""
        self.edit_contact(None)
    
    def edit_contact(self, contact_id):
        """Open dialog to edit or create a contact"""
        # Find contact if editing
        contact = None
        if contact_id is not None:
            contact = next((c for c in self.contacts if c['id'] == contact_id), None)
        
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Contact" if contact else "New Contact")
        dialog.geometry("650x700")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(
            dialog,
            text="Edit Contact" if contact else "Create New Contact",
            font=('Georgia', 16, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(pady=20)
        
        # Form with scrolling
        form_container = tk.Frame(dialog, bg=self.colors['bg'])
        form_container.pack(fill='both', expand=True, padx=40, pady=10)
        
        canvas = tk.Canvas(form_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(form_container, orient="vertical", command=canvas.yview)
        form_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        form_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=form_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        fields = {}
        
        # Name
        tk.Label(form_frame, text="Name:*", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        name_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                             fg=self.colors['text_light'], insertbackground=self.colors['gold'])
        name_entry.insert(0, contact['name'] if contact else '')
        name_entry.pack(fill='x', pady=(0, 15))
        self.add_entry_context_menu(name_entry)
        fields['name'] = name_entry
        
        # Company
        tk.Label(form_frame, text="Company:", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        company_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                                fg=self.colors['text_light'], insertbackground=self.colors['gold'])
        company_entry.insert(0, contact.get('company', '') if contact else '')
        company_entry.pack(fill='x', pady=(0, 15))
        self.add_entry_context_menu(company_entry)
        fields['company'] = company_entry
        
        # Role
        tk.Label(form_frame, text="Role/Title:", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        role_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                             fg=self.colors['text_light'], insertbackground=self.colors['gold'])
        role_entry.insert(0, contact.get('role', '') if contact else '')
        role_entry.pack(fill='x', pady=(0, 15))
        self.add_entry_context_menu(role_entry)
        fields['role'] = role_entry
        
        # Email
        tk.Label(form_frame, text="Email:", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        email_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                              fg=self.colors['text_light'], insertbackground=self.colors['gold'])
        email_entry.insert(0, contact.get('email', '') if contact else '')
        email_entry.pack(fill='x', pady=(0, 15))
        self.add_entry_context_menu(email_entry)
        fields['email'] = email_entry
        
        # Phone
        tk.Label(form_frame, text="Phone:", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        phone_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                              fg=self.colors['text_light'], insertbackground=self.colors['gold'])
        phone_entry.insert(0, contact.get('phone', '') if contact else '')
        phone_entry.pack(fill='x', pady=(0, 15))
        self.add_entry_context_menu(phone_entry)
        fields['phone'] = phone_entry
        
        # Tags (checkboxes)
        tk.Label(form_frame, text="Tags:", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        tag_frame = tk.Frame(form_frame, bg=self.colors['bg'])
        tag_frame.pack(anchor='w', pady=(0, 15))
        
        tag_vars = {}
        existing_tags = contact.get('tags', []) if contact else []
        for tag in ['Client', 'Partner', 'Investor', 'Vendor', 'Team']:
            var = tk.BooleanVar(value=(tag in existing_tags))
            tk.Checkbutton(
                tag_frame,
                text=tag,
                variable=var,
                font=('Georgia', 10),
                bg=self.colors['bg'],
                fg=self.colors['text_light'],
                selectcolor=self.colors['card_bg']
            ).pack(side='left', padx=(0, 10))
            tag_vars[tag] = var
        
        fields['tags'] = tag_vars
        
        # Last Contact Date
        tk.Label(form_frame, text="Last Contact Date (YYYY-MM-DD):", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        last_contact_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                                     fg=self.colors['text_light'], insertbackground=self.colors['gold'], width=20)
        last_contact_entry.insert(0, contact.get('last_contact', '') if contact else '')
        last_contact_entry.pack(anchor='w', pady=(0, 15))
        self.add_entry_context_menu(last_contact_entry)
        fields['last_contact'] = last_contact_entry
        
        # Notes
        tk.Label(form_frame, text="Notes:", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        notes_text = tk.Text(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                            fg=self.colors['text_light'], insertbackground=self.colors['gold'],
                            height=4, wrap=tk.WORD)
        notes_text.insert('1.0', contact.get('notes', '') if contact else '')
        notes_text.pack(fill='x', pady=(0, 15))
        self.add_text_context_menu(notes_text)
        fields['notes'] = notes_text
        
        # Save function
        def save_contact():
            import uuid
            
            selected_tags = [tag for tag, var in fields['tags'].items() if var.get()]
            
            contact_data = {
                'id': contact['id'] if contact else str(uuid.uuid4()),
                'name': fields['name'].get().strip(),
                'company': fields['company'].get().strip(),
                'role': fields['role'].get().strip(),
                'email': fields['email'].get().strip(),
                'phone': fields['phone'].get().strip(),
                'tags': selected_tags,
                'last_contact': fields['last_contact'].get().strip(),
                'notes': fields['notes'].get('1.0', 'end-1c').strip()
            }
            
            if not contact_data['name']:
                messagebox.showerror("Error", "Contact name is required!")
                return
            
            if contact:
                # Update existing contact
                for i, c in enumerate(self.contacts):
                    if c['id'] == contact['id']:
                        self.contacts[i] = contact_data
                        break
            else:
                # Add new contact
                self.contacts.append(contact_data)
            
            self.save_contacts()
            dialog.destroy()
            self.display_contacts()
            messagebox.showinfo("Success", "Contact saved!")
        
        # Buttons
        btn_frame = tk.Frame(dialog, bg=self.colors['bg'])
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="💾 Save Contact", font=('Georgia', 11, 'bold'),
                 bg=self.colors['gold'], fg=self.colors['navy'], relief='flat',
                 padx=20, pady=8, cursor='hand2', command=save_contact).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="Cancel", font=('Georgia', 11), bg=self.colors['card_bg'],
                 fg=self.colors['text_light'], relief='flat', padx=20, pady=8,
                 cursor='hand2', command=dialog.destroy).pack(side='left', padx=5)
    
    def delete_contact(self, contact_id):
        """Delete a contact"""
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this contact?"):
            self.contacts = [c for c in self.contacts if c['id'] != contact_id]
            self.save_contacts()
            self.display_contacts()
            messagebox.showinfo("Deleted", "Contact deleted successfully!")
    
    # ============================================================================
    # DOCUMENT MANAGEMENT FUNCTIONS
    # ============================================================================
    
    def load_documents(self):
        """Load documents from JSON"""
        doc_file = self.base_dir / 'documents' / 'documents.json'
        
        if doc_file.exists():
            try:
                with open(doc_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_documents(self):
        """Save documents to JSON"""
        doc_file = self.base_dir / 'documents' / 'documents.json'
        doc_file.parent.mkdir(exist_ok=True)
        
        with open(doc_file, 'w', encoding='utf-8') as f:
            json.dump(self.documents, f, indent=2)
        
        print("✓ Saved documents")
    
    def display_documents(self):
        """Display all documents in the list"""
        # Clear current display
        for widget in self.document_list_frame.winfo_children():
            widget.destroy()
        
        # Get filtered documents
        filtered_docs = self.get_filtered_documents()
        
        if not filtered_docs:
            tk.Label(
                self.document_list_frame,
                text="No documents found. Click '➕ Add Document' to add one!",
                font=('Georgia', 13),
                bg=self.colors['bg'],
                fg=self.colors['text_dark']
            ).pack(pady=50)
            return
        
        # Display each document
        for doc in filtered_docs:
            self.create_document_card(doc)
    
    def create_document_card(self, doc):
        """Create a document card widget"""
        # Document card
        card = tk.Frame(self.document_list_frame, bg=self.colors['card_bg'], relief='solid', borderwidth=1)
        card.pack(fill='x', pady=8, padx=10)
        
        # Inner padding
        inner = tk.Frame(card, bg=self.colors['card_bg'])
        inner.pack(fill='x', padx=20, pady=15)
        
        # Top row: name, category, version, buttons
        top_row = tk.Frame(inner, bg=self.colors['card_bg'])
        top_row.pack(fill='x', pady=(0, 10))
        
        # Document name
        tk.Label(
            top_row,
            text=f"📄 {doc['name']}",
            font=('Georgia', 14, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light']
        ).pack(side='left')
        
        # Category badge
        category_colors = {
            'Contract': self.colors['urgent_red'],
            'Report': self.colors['olive_green'],
            'Presentation': self.colors['gold'],
            'Legal': self.colors['navy'],
            'Financial': self.colors['warning_gold'],
            'Strategic': self.colors['gold']
        }
        
        tk.Label(
            top_row,
            text=doc['category'],
            font=('Georgia', 9, 'bold'),
            bg=category_colors.get(doc['category'], self.colors['text_dark']),
            fg='white',
            padx=8,
            pady=2
        ).pack(side='left', padx=(10, 0))
        
        # Version
        if doc.get('version'):
            tk.Label(
                top_row,
                text=doc['version'],
                font=('Georgia', 9),
                bg=self.colors['content_bg'],
                fg=self.colors['text_light'],
                padx=6,
                pady=2
            ).pack(side='left', padx=(10, 0))
        
        # Open button
        tk.Button(
            top_row,
            text="📂 Open",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['olive_green'],
            fg='white',
            relief='flat',
            padx=10,
            pady=2,
            cursor='hand2',
            command=lambda: self.open_document(doc['file_path'])
        ).pack(side='right', padx=2)
        
        # Edit button
        tk.Button(
            top_row,
            text="✏️",
            font=('Georgia', 11),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=8,
            pady=2,
            cursor='hand2',
            command=lambda: self.edit_document(doc['id'])
        ).pack(side='right', padx=2)
        
        # Delete button
        tk.Button(
            top_row,
            text="🗑️",
            font=('Georgia', 11),
            bg=self.colors['urgent_red'],
            fg='white',
            relief='flat',
            padx=8,
            pady=2,
            cursor='hand2',
            command=lambda: self.delete_document(doc['id'])
        ).pack(side='right', padx=2)
        
        # File path
        tk.Label(
            inner,
            text=f"📁 {doc['file_path']}",
            font=('Georgia', 9),
            bg=self.colors['card_bg'],
            fg=self.colors['text_dark']
        ).pack(anchor='w', pady=(0, 8))
        
        # Description
        if doc.get('description'):
            tk.Label(
                inner,
                text=doc['description'],
                font=('Georgia', 10),
                bg=self.colors['card_bg'],
                fg=self.colors['text_light'],
                wraplength=800,
                justify='left'
            ).pack(anchor='w', pady=(0, 8))
        
        # Bottom row: tags and date
        bottom_row = tk.Frame(inner, bg=self.colors['card_bg'])
        bottom_row.pack(fill='x')
        
        # Tags
        if doc.get('tags'):
            tags_text = " • ".join(doc['tags'])
            tk.Label(
                bottom_row,
                text=f"🏷️ {tags_text}",
                font=('Georgia', 9),
                bg=self.colors['card_bg'],
                fg=self.colors['gold']
            ).pack(side='left', padx=(0, 20))
        
        # Date added
        if doc.get('date_added'):
            tk.Label(
                bottom_row,
                text=f"Added: {doc['date_added']}",
                font=('Georgia', 9),
                bg=self.colors['card_bg'],
                fg=self.colors['text_dark']
            ).pack(side='left')
    
    def get_filtered_documents(self):
        """Get documents based on current filter and search"""
        docs = self.documents
        
        # Apply category filter
        filter_value = self.document_filter.get()
        if filter_value != "All":
            docs = [d for d in docs if d.get('category') == filter_value]
        
        # Apply search
        search_text = self.document_search_var.get().lower()
        if search_text:
            docs = [d for d in docs if 
                   search_text in d.get('name', '').lower() or
                   search_text in d.get('description', '').lower() or
                   search_text in d.get('file_path', '').lower() or
                   any(search_text in tag.lower() for tag in d.get('tags', []))]
        
        return docs
    
    def filter_documents(self):
        """Refresh document display with current filter"""
        self.display_documents()
    
    def open_document(self, file_path):
        """Open a document using system default application"""
        import subprocess
        import os
        
        try:
            # Check if it's a URL
            if file_path.startswith('http://') or file_path.startswith('https://'):
                import webbrowser
                webbrowser.open(file_path)
            else:
                # Open local file
                if os.path.exists(file_path):
                    os.startfile(file_path)  # Windows
                else:
                    messagebox.showwarning("File Not Found", f"The file does not exist:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Error Opening File", f"Could not open file:\n{str(e)}")
    
    def open_documents_folder(self):
        """Open the documents folder in file explorer"""
        docs_folder = self.base_dir / 'documents' / 'files'
        docs_folder.mkdir(parents=True, exist_ok=True)
        
        try:
            os.startfile(str(docs_folder))
        except Exception as e:
            messagebox.showerror("Error", f"Could not open folder:\n{str(e)}")
    
    def add_new_document(self):
        """Open dialog to add a new document"""
        self.edit_document(None)
    
    def edit_document(self, doc_id):
        """Open dialog to edit or create a document"""
        # Find document if editing
        doc = None
        if doc_id is not None:
            doc = next((d for d in self.documents if d['id'] == doc_id), None)
        
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Document" if doc else "New Document")
        dialog.geometry("650x650")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(
            dialog,
            text="Edit Document" if doc else "Add New Document",
            font=('Georgia', 16, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(pady=20)
        
        # Form
        form_frame = tk.Frame(dialog, bg=self.colors['bg'])
        form_frame.pack(fill='both', expand=True, padx=40, pady=10)
        
        fields = {}
        
        # Name
        tk.Label(form_frame, text="Document Name:*", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        name_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                             fg=self.colors['text_light'], insertbackground=self.colors['gold'])
        name_entry.insert(0, doc['name'] if doc else '')
        name_entry.pack(fill='x', pady=(0, 15))
        self.add_entry_context_menu(name_entry)
        fields['name'] = name_entry
        
        # Category
        tk.Label(form_frame, text="Category:*", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        category_var = tk.StringVar(value=doc['category'] if doc else 'Report')
        category_dropdown = ttk.Combobox(
            form_frame,
            textvariable=category_var,
            values=['Contract', 'Report', 'Presentation', 'Legal', 'Financial', 'Strategic'],
            state='readonly',
            width=20
        )
        category_dropdown.pack(anchor='w', pady=(0, 15))
        fields['category'] = category_var
        
        # File Path/URL
        tk.Label(form_frame, text="File Path or URL:*", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        path_frame = tk.Frame(form_frame, bg=self.colors['bg'])
        path_frame.pack(fill='x', pady=(0, 15))
        
        path_entry = tk.Entry(path_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                             fg=self.colors['text_light'], insertbackground=self.colors['gold'])
        path_entry.insert(0, doc['file_path'] if doc else '')
        path_entry.pack(side='left', fill='x', expand=True, padx=(0, 10))
        self.add_entry_context_menu(path_entry)
        fields['file_path'] = path_entry
        
        # Browse and import file button
        def browse_and_import():
            from tkinter import filedialog
            import shutil
            
            filename = filedialog.askopenfilename(title="Select Document to Import")
            if filename:
                # Get category for subfolder
                category = category_var.get().lower().replace(' ', '_')
                
                # Create category subfolder in documents
                dest_folder = self.base_dir / 'documents' / 'files' / category
                dest_folder.mkdir(parents=True, exist_ok=True)
                
                # Get original filename
                original_name = os.path.basename(filename)
                dest_path = dest_folder / original_name
                
                # If file already exists, add number
                counter = 1
                while dest_path.exists():
                    name_parts = os.path.splitext(original_name)
                    new_name = f"{name_parts[0]}_{counter}{name_parts[1]}"
                    dest_path = dest_folder / new_name
                    counter += 1
                
                try:
                    # Copy file to app documents folder
                    shutil.copy2(filename, dest_path)
                    
                    # Update path entry with relative path
                    path_entry.delete(0, tk.END)
                    path_entry.insert(0, str(dest_path))
                    
                    messagebox.showinfo("Success", f"Document imported to:\n{dest_path}")
                except Exception as e:
                    messagebox.showerror("Import Error", f"Could not import file:\n{str(e)}")
        
        btn_frame_browse = tk.Frame(path_frame, bg=self.colors['bg'])
        btn_frame_browse.pack(side='left')
        
        tk.Button(
            btn_frame_browse,
            text="📥 Import File",
            font=('Georgia', 9, 'bold'),
            bg=self.colors['olive_green'],
            fg='white',
            relief='flat',
            padx=10,
            pady=4,
            cursor='hand2',
            command=browse_and_import
        ).pack(side='left', padx=2)
        
        # Or just browse for existing path/URL
        def browse_path():
            from tkinter import filedialog
            filename = filedialog.askopenfilename(title="Link to Existing Document")
            if filename:
                path_entry.delete(0, tk.END)
                path_entry.insert(0, filename)
        
        tk.Button(
            btn_frame_browse,
            text="🔗 Link Path",
            font=('Georgia', 9),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            relief='flat',
            padx=10,
            pady=4,
            cursor='hand2',
            command=browse_path
        ).pack(side='left')
        
        # Version
        tk.Label(form_frame, text="Version (optional):", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        version_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                                fg=self.colors['text_light'], insertbackground=self.colors['gold'], width=15)
        version_entry.insert(0, doc.get('version', '') if doc else '')
        version_entry.pack(anchor='w', pady=(0, 15))
        self.add_entry_context_menu(version_entry)
        fields['version'] = version_entry
        
        # Tags
        tk.Label(form_frame, text="Tags (comma-separated):", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        tags_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                             fg=self.colors['text_light'], insertbackground=self.colors['gold'])
        if doc and doc.get('tags'):
            tags_entry.insert(0, ', '.join(doc['tags']))
        tags_entry.pack(fill='x', pady=(0, 15))
        self.add_entry_context_menu(tags_entry)
        fields['tags'] = tags_entry
        
        # Description
        tk.Label(form_frame, text="Description:", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        desc_text = tk.Text(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                           fg=self.colors['text_light'], insertbackground=self.colors['gold'],
                           height=4, wrap=tk.WORD)
        desc_text.insert('1.0', doc.get('description', '') if doc else '')
        desc_text.pack(fill='x', pady=(0, 15))
        self.add_text_context_menu(desc_text)
        fields['description'] = desc_text
        
        # Save function
        def save_document():
            import uuid
            from datetime import datetime
            
            tags_text = fields['tags'].get().strip()
            tags_list = [t.strip() for t in tags_text.split(',') if t.strip()]
            
            doc_data = {
                'id': doc['id'] if doc else str(uuid.uuid4()),
                'name': fields['name'].get().strip(),
                'category': fields['category'].get(),
                'file_path': fields['file_path'].get().strip(),
                'version': fields['version'].get().strip(),
                'tags': tags_list,
                'description': fields['description'].get('1.0', 'end-1c').strip(),
                'date_added': doc['date_added'] if doc else datetime.now().strftime('%Y-%m-%d')
            }
            
            if not doc_data['name']:
                messagebox.showerror("Error", "Document name is required!")
                return
            
            if not doc_data['file_path']:
                messagebox.showerror("Error", "File path or URL is required!")
                return
            
            if doc:
                # Update existing document
                for i, d in enumerate(self.documents):
                    if d['id'] == doc['id']:
                        self.documents[i] = doc_data
                        break
            else:
                # Add new document
                self.documents.append(doc_data)
            
            self.save_documents()
            dialog.destroy()
            self.display_documents()
            messagebox.showinfo("Success", "Document saved!")
        
        # Buttons
        btn_frame = tk.Frame(dialog, bg=self.colors['bg'])
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="💾 Save Document", font=('Georgia', 11, 'bold'),
                 bg=self.colors['gold'], fg=self.colors['navy'], relief='flat',
                 padx=20, pady=8, cursor='hand2', command=save_document).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="Cancel", font=('Georgia', 11), bg=self.colors['card_bg'],
                 fg=self.colors['text_light'], relief='flat', padx=20, pady=8,
                 cursor='hand2', command=dialog.destroy).pack(side='left', padx=5)
    
    def delete_document(self, doc_id):
        """Delete a document reference"""
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this document reference?\n\n(This will not delete the actual file)"):
            self.documents = [d for d in self.documents if d['id'] != doc_id]
            self.save_documents()
            self.display_documents()
            messagebox.showinfo("Deleted", "Document reference deleted successfully!")
    
    # ============================================================================
    # REVENUE/EXPENSE TRACKER FUNCTIONS
    # ============================================================================
    
    def load_transactions(self):
        """Load transactions from JSON"""
        trans_file = self.base_dir / 'financial' / 'transactions.json'
        
        if trans_file.exists():
            try:
                with open(trans_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_transactions(self):
        """Save transactions to JSON"""
        trans_file = self.base_dir / 'financial' / 'transactions.json'
        trans_file.parent.mkdir(exist_ok=True)
        
        with open(trans_file, 'w', encoding='utf-8') as f:
            json.dump(self.transactions, f, indent=2)
        
        print("✓ Saved transactions")
    
    def display_transactions(self):
        """Display all transactions in the list"""
        # Clear current display
        for widget in self.transaction_list_frame.winfo_children():
            widget.destroy()
        
        # Get filtered transactions
        filtered_trans = self.get_filtered_transactions()
        
        # Calculate totals
        revenue = sum(t['amount'] for t in filtered_trans if t['type'] == 'Revenue')
        expenses = sum(t['amount'] for t in filtered_trans if t['type'] == 'Expense')
        net = revenue - expenses
        
        # Update summary labels
        self.revenue_label.config(text=f"Revenue: ${revenue:,.2f}")
        self.expense_label.config(text=f"Expenses: ${expenses:,.2f}")
        self.profit_label.config(text=f"Net: ${net:,.2f}")
        
        if not filtered_trans:
            tk.Label(
                self.transaction_list_frame,
                text="No transactions found. Click '➕ Add Transaction' to create one!",
                font=('Georgia', 13),
                bg=self.colors['bg'],
                fg=self.colors['text_dark']
            ).pack(pady=50)
            return
        
        # Sort by date (newest first)
        filtered_trans.sort(key=lambda x: x.get('date', ''), reverse=True)
        
        # Display each transaction
        for trans in filtered_trans:
            self.create_transaction_card(trans)
    
    def create_transaction_card(self, trans):
        """Create a transaction card widget"""
        # Transaction card
        card = tk.Frame(self.transaction_list_frame, bg=self.colors['card_bg'], relief='solid', borderwidth=1)
        card.pack(fill='x', pady=8, padx=10)
        
        # Inner padding
        inner = tk.Frame(card, bg=self.colors['card_bg'])
        inner.pack(fill='x', padx=20, pady=15)
        
        # Top row: description, type badge, amount, buttons
        top_row = tk.Frame(inner, bg=self.colors['card_bg'])
        top_row.pack(fill='x', pady=(0, 10))
        
        # Description
        tk.Label(
            top_row,
            text=trans['description'],
            font=('Georgia', 14, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light']
        ).pack(side='left')
        
        # Type badge
        type_colors = {
            'Revenue': self.colors['olive_green'],
            'Expense': self.colors['urgent_red']
        }
        
        tk.Label(
            top_row,
            text=trans['type'],
            font=('Georgia', 9, 'bold'),
            bg=type_colors.get(trans['type'], self.colors['text_dark']),
            fg='white',
            padx=8,
            pady=2
        ).pack(side='left', padx=(10, 0))
        
        # Category badge
        tk.Label(
            top_row,
            text=trans['category'],
            font=('Georgia', 9),
            bg=self.colors['content_bg'],
            fg=self.colors['text_light'],
            padx=6,
            pady=2
        ).pack(side='left', padx=(10, 0))
        
        # Amount
        amount_color = self.colors['olive_green'] if trans['type'] == 'Revenue' else self.colors['urgent_red']
        amount_prefix = '+' if trans['type'] == 'Revenue' else '-'
        
        tk.Label(
            top_row,
            text=f"{amount_prefix}${trans['amount']:,.2f}",
            font=('Georgia', 14, 'bold'),
            bg=self.colors['card_bg'],
            fg=amount_color
        ).pack(side='right', padx=(20, 0))
        
        # Edit button
        tk.Button(
            top_row,
            text="✏️",
            font=('Georgia', 11),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=8,
            pady=2,
            cursor='hand2',
            command=lambda: self.edit_transaction(trans['id'])
        ).pack(side='right', padx=2)
        
        # Delete button
        tk.Button(
            top_row,
            text="🗑️",
            font=('Georgia', 11),
            bg=self.colors['urgent_red'],
            fg='white',
            relief='flat',
            padx=8,
            pady=2,
            cursor='hand2',
            command=lambda: self.delete_transaction(trans['id'])
        ).pack(side='right', padx=2)
        
        # Bottom row: date and notes
        bottom_row = tk.Frame(inner, bg=self.colors['card_bg'])
        bottom_row.pack(fill='x')
        
        # Date
        tk.Label(
            bottom_row,
            text=f"📅 {trans['date']}",
            font=('Georgia', 10),
            bg=self.colors['card_bg'],
            fg=self.colors['text_dark']
        ).pack(side='left', padx=(0, 20))
        
        # Notes
        if trans.get('notes'):
            tk.Label(
                bottom_row,
                text=trans['notes'],
                font=('Georgia', 10, 'italic'),
                bg=self.colors['card_bg'],
                fg=self.colors['text_dark'],
                wraplength=600
            ).pack(side='left')
        
        # Recurring indicator
        if trans.get('recurring'):
            tk.Label(
                bottom_row,
                text="🔄 Recurring",
                font=('Georgia', 9, 'bold'),
                bg=self.colors['gold'],
                fg=self.colors['navy'],
                padx=6,
                pady=2
            ).pack(side='right')
    
    def get_filtered_transactions(self):
        """Get transactions based on current filter"""
        trans = self.transactions
        
        # Apply type filter
        type_filter = self.transaction_filter.get()
        if type_filter != "All":
            trans = [t for t in trans if t['type'] == type_filter]
        
        # Apply category filter
        category_filter = self.transaction_category_filter.get()
        if category_filter != "All":
            trans = [t for t in trans if t['category'] == category_filter]
        
        return trans
    
    def filter_transactions(self):
        """Refresh transaction display with current filter"""
        self.display_transactions()
    
    def add_new_transaction(self):
        """Open dialog to add a new transaction"""
        self.edit_transaction(None)
    
    def edit_transaction(self, trans_id):
        """Open dialog to edit or create a transaction"""
        # Find transaction if editing
        trans = None
        if trans_id is not None:
            trans = next((t for t in self.transactions if t['id'] == trans_id), None)
        
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Transaction" if trans else "New Transaction")
        dialog.geometry("600x700")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(
            dialog,
            text="Edit Transaction" if trans else "Add New Transaction",
            font=('Georgia', 16, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(pady=20)
        
        # Form
        form_frame = tk.Frame(dialog, bg=self.colors['bg'])
        form_frame.pack(fill='both', expand=True, padx=40, pady=10)
        
        fields = {}
        
        # Type
        tk.Label(form_frame, text="Type:*", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        type_var = tk.StringVar(value=trans['type'] if trans else 'Revenue')
        type_frame = tk.Frame(form_frame, bg=self.colors['bg'])
        type_frame.pack(anchor='w', pady=(0, 15))
        
        tk.Radiobutton(type_frame, text="Revenue", variable=type_var, value='Revenue',
                      font=('Georgia', 10), bg=self.colors['bg'], fg=self.colors['text_light'],
                      selectcolor=self.colors['card_bg']).pack(side='left', padx=(0, 20))
        
        tk.Radiobutton(type_frame, text="Expense", variable=type_var, value='Expense',
                      font=('Georgia', 10), bg=self.colors['bg'], fg=self.colors['text_light'],
                      selectcolor=self.colors['card_bg']).pack(side='left')
        
        fields['type'] = type_var
        
        # Description
        tk.Label(form_frame, text="Description:*", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        desc_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                             fg=self.colors['text_light'], insertbackground=self.colors['gold'])
        desc_entry.insert(0, trans['description'] if trans else '')
        desc_entry.pack(fill='x', pady=(0, 15))
        self.add_entry_context_menu(desc_entry)
        fields['description'] = desc_entry
        
        # Amount
        tk.Label(form_frame, text="Amount:*", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        amount_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                               fg=self.colors['text_light'], insertbackground=self.colors['gold'], width=20)
        amount_entry.insert(0, str(trans['amount']) if trans else '')
        amount_entry.pack(anchor='w', pady=(0, 15))
        self.add_entry_context_menu(amount_entry)
        fields['amount'] = amount_entry
        
        # Category
        tk.Label(form_frame, text="Category:*", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        category_var = tk.StringVar(value=trans['category'] if trans else 'Sales')
        category_dropdown = ttk.Combobox(
            form_frame,
            textvariable=category_var,
            values=['Sales', 'Investments', 'Operations', 'Marketing', 'Payroll', 'Legal', 'Other'],
            state='readonly',
            width=20
        )
        category_dropdown.pack(anchor='w', pady=(0, 15))
        fields['category'] = category_var
        
        # Date
        tk.Label(form_frame, text="Date (YYYY-MM-DD):*", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        from datetime import datetime
        default_date = trans['date'] if trans else datetime.now().strftime('%Y-%m-%d')
        
        date_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                             fg=self.colors['text_light'], insertbackground=self.colors['gold'], width=20)
        date_entry.insert(0, default_date)
        date_entry.pack(anchor='w', pady=(0, 15))
        self.add_entry_context_menu(date_entry)
        fields['date'] = date_entry
        
        # Recurring
        recurring_var = tk.BooleanVar(value=trans.get('recurring', False) if trans else False)
        tk.Checkbutton(
            form_frame,
            text="Recurring transaction",
            variable=recurring_var,
            font=('Georgia', 10),
            bg=self.colors['bg'],
            fg=self.colors['text_light'],
            selectcolor=self.colors['card_bg']
        ).pack(anchor='w', pady=(0, 15))
        fields['recurring'] = recurring_var
        
        # Notes
        tk.Label(form_frame, text="Notes:", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        notes_text = tk.Text(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                            fg=self.colors['text_light'], insertbackground=self.colors['gold'],
                            height=4, wrap=tk.WORD)
        notes_text.insert('1.0', trans.get('notes', '') if trans else '')
        notes_text.pack(fill='x', pady=(0, 15))
        self.add_text_context_menu(notes_text)
        fields['notes'] = notes_text
        
        # Save function
        def save_transaction():
            import uuid
            
            try:
                amount = float(fields['amount'].get().strip())
            except ValueError:
                messagebox.showerror("Error", "Amount must be a valid number!")
                return
            
            trans_data = {
                'id': trans['id'] if trans else str(uuid.uuid4()),
                'type': fields['type'].get(),
                'description': fields['description'].get().strip(),
                'amount': amount,
                'category': fields['category'].get(),
                'date': fields['date'].get().strip(),
                'recurring': fields['recurring'].get(),
                'notes': fields['notes'].get('1.0', 'end-1c').strip()
            }
            
            if not trans_data['description']:
                messagebox.showerror("Error", "Description is required!")
                return
            
            if trans:
                # Update existing transaction
                for i, t in enumerate(self.transactions):
                    if t['id'] == trans['id']:
                        self.transactions[i] = trans_data
                        break
            else:
                # Add new transaction
                self.transactions.append(trans_data)
            
            self.save_transactions()
            dialog.destroy()
            self.display_transactions()
            messagebox.showinfo("Success", "Transaction saved!")
        
        # Buttons
        btn_frame = tk.Frame(dialog, bg=self.colors['bg'])
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="💾 Save Transaction", font=('Georgia', 11, 'bold'),
                 bg=self.colors['gold'], fg=self.colors['navy'], relief='flat',
                 padx=20, pady=8, cursor='hand2', command=save_transaction).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="Cancel", font=('Georgia', 11), bg=self.colors['card_bg'],
                 fg=self.colors['text_light'], relief='flat', padx=20, pady=8,
                 cursor='hand2', command=dialog.destroy).pack(side='left', padx=5)
    
    def delete_transaction(self, trans_id):
        """Delete a transaction"""
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this transaction?"):
            self.transactions = [t for t in self.transactions if t['id'] != trans_id]
            self.save_transactions()
            self.display_transactions()
            messagebox.showinfo("Deleted", "Transaction deleted successfully!")
    
    # ============================================================================
    # GOAL TRACKING FUNCTIONS
    # ============================================================================
    
    def load_tracked_goals(self):
        """Load tracked goals from JSON"""
        goal_file = self.base_dir / 'goals' / 'tracked_goals.json'
        
        if goal_file.exists():
            try:
                with open(goal_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_tracked_goals(self):
        """Save tracked goals to JSON"""
        goal_file = self.base_dir / 'goals' / 'tracked_goals.json'
        goal_file.parent.mkdir(exist_ok=True)
        
        with open(goal_file, 'w', encoding='utf-8') as f:
            json.dump(self.tracked_goals, f, indent=2)
        
        print("✓ Saved goals")
    
    def display_goals(self):
        """Display all goals in the list"""
        # Clear current display
        for widget in self.goal_list_frame.winfo_children():
            widget.destroy()
        
        # Get filtered goals
        filtered_goals = self.get_filtered_goals()
        
        if not filtered_goals:
            tk.Label(
                self.goal_list_frame,
                text="No goals found. Click '➕ Add Goal' to create one!",
                font=('Georgia', 13),
                bg=self.colors['bg'],
                fg=self.colors['text_dark']
            ).pack(pady=50)
            return
        
        # Display each goal
        for goal in filtered_goals:
            self.create_goal_card(goal)
    
    def create_goal_card(self, goal):
        """Create a goal card widget with progress bar"""
        # Goal card
        card = tk.Frame(self.goal_list_frame, bg=self.colors['card_bg'], relief='solid', borderwidth=1)
        card.pack(fill='x', pady=10, padx=10)
        
        # Inner padding
        inner = tk.Frame(card, bg=self.colors['card_bg'])
        inner.pack(fill='x', padx=20, pady=15)
        
        # Top row: title, status badge, buttons
        top_row = tk.Frame(inner, bg=self.colors['card_bg'])
        top_row.pack(fill='x', pady=(0, 15))
        
        # Title
        tk.Label(
            top_row,
            text=goal['title'],
            font=('Georgia', 15, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light']
        ).pack(side='left')
        
        # Status badge
        status_colors = {
            'Not Started': self.colors['text_dark'],
            'In Progress': self.colors['warning_gold'],
            'Completed': self.colors['olive_green'],
            'On Hold': self.colors['urgent_red']
        }
        
        tk.Label(
            top_row,
            text=goal['status'],
            font=('Georgia', 9, 'bold'),
            bg=status_colors.get(goal['status'], self.colors['text_dark']),
            fg='white',
            padx=8,
            pady=2
        ).pack(side='left', padx=(10, 0))
        
        # Category badge
        tk.Label(
            top_row,
            text=goal['category'],
            font=('Georgia', 9),
            bg=self.colors['content_bg'],
            fg=self.colors['text_light'],
            padx=6,
            pady=2
        ).pack(side='left', padx=(10, 0))
        
        # Edit button
        tk.Button(
            top_row,
            text="✏️",
            font=('Georgia', 11),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=8,
            pady=2,
            cursor='hand2',
            command=lambda: self.edit_goal(goal['id'])
        ).pack(side='right', padx=2)
        
        # Delete button
        tk.Button(
            top_row,
            text="🗑️",
            font=('Georgia', 11),
            bg=self.colors['urgent_red'],
            fg='white',
            relief='flat',
            padx=8,
            pady=2,
            cursor='hand2',
            command=lambda: self.delete_goal(goal['id'])
        ).pack(side='right', padx=2)
        
        # Progress bar
        progress = goal.get('progress', 0)
        progress_row = tk.Frame(inner, bg=self.colors['card_bg'])
        progress_row.pack(fill='x', pady=(0, 10))
        
        # Progress label
        tk.Label(
            progress_row,
            text=f"{progress}%",
            font=('Georgia', 12, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['gold']
        ).pack(side='left', padx=(0, 10))
        
        # Progress bar background
        bar_bg = tk.Frame(progress_row, bg=self.colors['content_bg'], height=20)
        bar_bg.pack(side='left', fill='x', expand=True)
        
        # Progress bar fill
        bar_color = self.colors['urgent_red'] if progress < 30 else (
            self.colors['warning_gold'] if progress < 70 else self.colors['olive_green']
        )
        
        bar_fill = tk.Frame(bar_bg, bg=bar_color, height=20)
        bar_fill.place(x=0, y=0, relwidth=progress/100, relheight=1)
        
        # Description
        if goal.get('description'):
            tk.Label(
                inner,
                text=goal['description'],
                font=('Georgia', 11),
                bg=self.colors['card_bg'],
                fg=self.colors['text_light'],
                wraplength=700,
                justify='left'
            ).pack(anchor='w', pady=(0, 10))
        
        # Milestones section
        if goal.get('milestones'):
            milestones_frame = tk.Frame(inner, bg=self.colors['card_bg'])
            milestones_frame.pack(fill='x', pady=(5, 0))
            
            tk.Label(
                milestones_frame,
                text="Milestones:",
                font=('Georgia', 10, 'bold'),
                bg=self.colors['card_bg'],
                fg=self.colors['gold']
            ).pack(anchor='w', pady=(0, 5))
            
            for idx, milestone in enumerate(goal['milestones']):
                milestone_row = tk.Frame(milestones_frame, bg=self.colors['card_bg'])
                milestone_row.pack(anchor='w', pady=2)
                
                var = tk.BooleanVar(value=milestone.get('completed', False))
                
                check = tk.Checkbutton(
                    milestone_row,
                    text=milestone['name'],
                    variable=var,
                    font=('Georgia', 10),
                    bg=self.colors['card_bg'],
                    fg=self.colors['text_light'],
                    selectcolor=self.colors['card_bg'],
                    command=lambda g_id=goal['id'], m_idx=idx, v=var: self.toggle_milestone(g_id, m_idx, v.get())
                )
                check.pack(side='left')
        
        # Bottom row: target date
        bottom_row = tk.Frame(inner, bg=self.colors['card_bg'])
        bottom_row.pack(fill='x', pady=(10, 0))
        
        if goal.get('target_date'):
            tk.Label(
                bottom_row,
                text=f"🎯 Target: {goal['target_date']}",
                font=('Georgia', 10),
                bg=self.colors['card_bg'],
                fg=self.colors['text_dark']
            ).pack(side='left')
    
    def get_filtered_goals(self):
        """Get goals based on current filter"""
        filter_value = self.goal_status_filter.get()
        
        if filter_value == "All":
            return self.tracked_goals
        else:
            return [g for g in self.tracked_goals if g['status'] == filter_value]
    
    def filter_goals(self):
        """Refresh goal display with current filter"""
        self.display_goals()
    
    def toggle_milestone(self, goal_id, milestone_idx, is_completed):
        """Toggle milestone completion and update progress"""
        for goal in self.tracked_goals:
            if goal['id'] == goal_id:
                goal['milestones'][milestone_idx]['completed'] = is_completed
                
                # Recalculate progress based on milestones
                total = len(goal['milestones'])
                completed = sum(1 for m in goal['milestones'] if m.get('completed', False))
                goal['progress'] = int((completed / total) * 100) if total > 0 else 0
                
                break
        
        self.save_tracked_goals()
        self.display_goals()
    
    def add_new_goal(self):
        """Open dialog to add a new goal"""
        self.edit_goal(None)
    
    def edit_goal(self, goal_id):
        """Open dialog to edit or create a goal"""
        # Find goal if editing
        goal = None
        if goal_id is not None:
            goal = next((g for g in self.tracked_goals if g['id'] == goal_id), None)
        
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Goal" if goal else "New Goal")
        dialog.geometry("650x750")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(
            dialog,
            text="Edit Goal" if goal else "Add New Goal",
            font=('Georgia', 16, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(pady=20)
        
        # Form with scrolling
        form_container = tk.Frame(dialog, bg=self.colors['bg'])
        form_container.pack(fill='both', expand=True, padx=40, pady=10)
        
        canvas = tk.Canvas(form_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(form_container, orient="vertical", command=canvas.yview)
        form_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        form_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=form_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        fields = {}
        
        # Title
        tk.Label(form_frame, text="Goal Title:*", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        title_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                              fg=self.colors['text_light'], insertbackground=self.colors['gold'])
        title_entry.insert(0, goal['title'] if goal else '')
        title_entry.pack(fill='x', pady=(0, 15))
        self.add_entry_context_menu(title_entry)
        fields['title'] = title_entry
        
        # Description
        tk.Label(form_frame, text="Description:", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        desc_text = tk.Text(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                           fg=self.colors['text_light'], insertbackground=self.colors['gold'],
                           height=3, wrap=tk.WORD)
        desc_text.insert('1.0', goal.get('description', '') if goal else '')
        desc_text.pack(fill='x', pady=(0, 15))
        self.add_text_context_menu(desc_text)
        fields['description'] = desc_text
        
        # Category
        tk.Label(form_frame, text="Category:*", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        category_var = tk.StringVar(value=goal['category'] if goal else 'Strategic')
        category_dropdown = ttk.Combobox(
            form_frame,
            textvariable=category_var,
            values=['Strategic', 'Financial', 'Operational', 'Growth'],
            state='readonly',
            width=20
        )
        category_dropdown.pack(anchor='w', pady=(0, 15))
        fields['category'] = category_var
        
        # Status
        tk.Label(form_frame, text="Status:*", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        status_var = tk.StringVar(value=goal['status'] if goal else 'Not Started')
        status_dropdown = ttk.Combobox(
            form_frame,
            textvariable=status_var,
            values=['Not Started', 'In Progress', 'Completed', 'On Hold'],
            state='readonly',
            width=20
        )
        status_dropdown.pack(anchor='w', pady=(0, 15))
        fields['status'] = status_var
        
        # Target Date
        tk.Label(form_frame, text="Target Date (YYYY-MM-DD):", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        date_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                             fg=self.colors['text_light'], insertbackground=self.colors['gold'], width=20)
        date_entry.insert(0, goal.get('target_date', '') if goal else '')
        date_entry.pack(anchor='w', pady=(0, 15))
        self.add_entry_context_menu(date_entry)
        fields['target_date'] = date_entry
        
        # Progress (manual override)
        tk.Label(form_frame, text="Progress % (0-100):", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        progress_entry = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                                 fg=self.colors['text_light'], insertbackground=self.colors['gold'], width=10)
        progress_entry.insert(0, str(goal.get('progress', 0)) if goal else '0')
        progress_entry.pack(anchor='w', pady=(0, 15))
        self.add_entry_context_menu(progress_entry)
        fields['progress'] = progress_entry
        
        # Milestones
        tk.Label(form_frame, text="Milestones (one per line):", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        
        milestones_text = tk.Text(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                                 fg=self.colors['text_light'], insertbackground=self.colors['gold'],
                                 height=5, wrap=tk.WORD)
        if goal and goal.get('milestones'):
            milestone_lines = '\n'.join(m['name'] for m in goal['milestones'])
            milestones_text.insert('1.0', milestone_lines)
        milestones_text.pack(fill='x', pady=(0, 15))
        self.add_text_context_menu(milestones_text)
        fields['milestones'] = milestones_text
        
        # Save function
        def save_goal():
            import uuid
            
            try:
                progress = int(fields['progress'].get().strip())
                progress = max(0, min(100, progress))  # Clamp to 0-100
            except ValueError:
                progress = 0
            
            # Parse milestones
            milestone_lines = fields['milestones'].get('1.0', 'end-1c').strip().split('\n')
            milestones = []
            if milestone_lines and milestone_lines[0]:
                # Keep existing completion status if editing
                existing_milestones = {m['name']: m.get('completed', False) for m in goal.get('milestones', [])} if goal else {}
                
                for line in milestone_lines:
                    line = line.strip()
                    if line:
                        milestones.append({
                            'name': line,
                            'completed': existing_milestones.get(line, False)
                        })
            
            goal_data = {
                'id': goal['id'] if goal else str(uuid.uuid4()),
                'title': fields['title'].get().strip(),
                'description': fields['description'].get('1.0', 'end-1c').strip(),
                'category': fields['category'].get(),
                'status': fields['status'].get(),
                'target_date': fields['target_date'].get().strip(),
                'progress': progress,
                'milestones': milestones
            }
            
            if not goal_data['title']:
                messagebox.showerror("Error", "Goal title is required!")
                return
            
            if goal:
                # Update existing goal
                for i, g in enumerate(self.tracked_goals):
                    if g['id'] == goal['id']:
                        self.tracked_goals[i] = goal_data
                        break
            else:
                # Add new goal
                self.tracked_goals.append(goal_data)
            
            self.save_tracked_goals()
            dialog.destroy()
            self.display_goals()
            messagebox.showinfo("Success", "Goal saved!")
        
        # Buttons
        btn_frame = tk.Frame(dialog, bg=self.colors['bg'])
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="💾 Save Goal", font=('Georgia', 11, 'bold'),
                 bg=self.colors['gold'], fg=self.colors['navy'], relief='flat',
                 padx=20, pady=8, cursor='hand2', command=save_goal).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="Cancel", font=('Georgia', 11), bg=self.colors['card_bg'],
                 fg=self.colors['text_light'], relief='flat', padx=20, pady=8,
                 cursor='hand2', command=dialog.destroy).pack(side='left', padx=5)
    
    def delete_goal(self, goal_id):
        """Delete a goal"""
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this goal?"):
            self.tracked_goals = [g for g in self.tracked_goals if g['id'] != goal_id]
            self.save_tracked_goals()
            self.display_goals()
            messagebox.showinfo("Deleted", "Goal deleted successfully!")
    
    # ==================== CALENDAR SECTION ====================
    
    def show_calendar(self):
        """Display calendar section with tabs for different views"""
        self.clear_screen()
        self.current_section = 'calendar'
        self.create_header("📅 CALENDAR")
        
        # Create notebook for tabs
        style = ttk.Style()
        style.theme_use('default')
        style.configure('Calendar.TNotebook', background=self.colors['bg'], borderwidth=0)
        style.configure('Calendar.TNotebook.Tab', 
                       background=self.colors['card_bg'],
                       foreground=self.colors['text_light'],
                       padding=[20, 10],
                       font=('Georgia', 11))
        style.map('Calendar.TNotebook.Tab',
                 background=[('selected', self.colors['gold'])],
                 foreground=[('selected', self.colors['navy'])])
        
        notebook = ttk.Notebook(self.main_container, style='Calendar.TNotebook')
        notebook.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Daily View Tab
        daily_tab = tk.Frame(notebook, bg=self.colors['bg'])
        notebook.add(daily_tab, text='📆 Daily')
        self.create_daily_view_tab(daily_tab)
        
        # Weekly View Tab
        weekly_tab = tk.Frame(notebook, bg=self.colors['bg'])
        notebook.add(weekly_tab, text='📅 Weekly')
        self.create_weekly_view_tab(weekly_tab)
        
        # Monthly View Tab
        monthly_tab = tk.Frame(notebook, bg=self.colors['bg'])
        notebook.add(monthly_tab, text='🗓️ Monthly')
        self.create_monthly_view_tab(monthly_tab)
        
        # Schedule Meeting Tab
        schedule_tab = tk.Frame(notebook, bg=self.colors['bg'])
        notebook.add(schedule_tab, text='➕ Schedule Meeting')
        self.create_schedule_meeting_tab(schedule_tab)
    
    def load_meetings(self):
        """Load meetings from JSON file"""
        meetings_file = self.base_dir / 'calendar' / 'meetings.json'
        if meetings_file.exists():
            try:
                with open(meetings_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_meetings(self):
        """Save meetings to JSON file"""
        meetings_dir = self.base_dir / 'calendar'
        meetings_dir.mkdir(exist_ok=True)
        meetings_file = meetings_dir / 'meetings.json'
        with open(meetings_file, 'w') as f:
            json.dump(self.meetings, f, indent=4)
    
    def get_holidays(self, year):
        """Get Canadian holidays for a given year"""
        holidays = {
            # Fixed Canadian holidays
            f"{year}-01-01": "New Year's Day",
            f"{year}-02-14": "Valentine's Day",
            f"{year}-07-01": "Canada Day",
            f"{year}-12-25": "Christmas Day",
            f"{year}-12-26": "Boxing Day",
            
            # 2025 Canadian holidays
            "2025-01-01": "New Year's Day",
            "2025-02-14": "Valentine's Day",
            "2025-02-17": "Family Day",  # 3rd Monday in February
            "2025-04-18": "Good Friday",
            "2025-04-21": "Easter Monday",
            "2025-05-19": "Victoria Day",  # Monday before May 25
            "2025-07-01": "Canada Day",
            "2025-08-04": "Civic Holiday",  # 1st Monday in August
            "2025-09-01": "Labour Day",  # 1st Monday in September
            "2025-10-13": "Thanksgiving",  # 2nd Monday in October
            "2025-11-11": "Remembrance Day",
            "2025-12-25": "Christmas Day",
            "2025-12-26": "Boxing Day",
            "2025-12-31": "New Year's Eve",
            
            # 2026 Canadian holidays
            "2026-01-01": "New Year's Day",
            "2026-02-14": "Valentine's Day",
            "2026-02-16": "Family Day",
            "2026-04-03": "Good Friday",
            "2026-04-06": "Easter Monday",
            "2026-05-18": "Victoria Day",
            "2026-07-01": "Canada Day",
            "2026-08-03": "Civic Holiday",
            "2026-09-07": "Labour Day",
            "2026-10-12": "Thanksgiving",
            "2026-11-11": "Remembrance Day",
            "2026-12-25": "Christmas Day",
            "2026-12-26": "Boxing Day",
        }
        return holidays
    
    def create_daily_view_tab(self, parent):
        """Create daily calendar view with hourly schedule"""
        # Top bar with date navigation
        nav_bar = tk.Frame(parent, bg=self.colors['bg'])
        nav_bar.pack(fill='x', padx=20, pady=15)
        
        # Previous day button
        tk.Button(
            nav_bar,
            text="◀ Previous",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            relief='flat',
            padx=15,
            pady=5,
            cursor='hand2',
            command=lambda: self.navigate_day(-1)
        ).pack(side='left', padx=5)
        
        # Current date display
        self.daily_date_label = tk.Label(
            nav_bar,
            text=self.current_calendar_date.strftime("%A, %B %d, %Y"),
            font=('Georgia', 14, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        )
        self.daily_date_label.pack(side='left', expand=True)
        
        # Today button
        tk.Button(
            nav_bar,
            text="Today",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=15,
            pady=5,
            cursor='hand2',
            command=lambda: self.navigate_to_today()
        ).pack(side='left', padx=5)
        
        # Next day button
        tk.Button(
            nav_bar,
            text="Next ▶",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            relief='flat',
            padx=15,
            pady=5,
            cursor='hand2',
            command=lambda: self.navigate_day(1)
        ).pack(side='left', padx=5)
        
        # Scrollable daily schedule
        canvas = tk.Canvas(parent, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(parent, orient='vertical', command=canvas.yview)
        self.daily_schedule_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        self.daily_schedule_frame.bind(
            '<Configure>',
            lambda e: canvas.configure(scrollregion=canvas.bbox('all'))
        )
        
        canvas.create_window((0, 0), window=self.daily_schedule_frame, anchor='nw', width=canvas.winfo_width())
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Bind canvas width changes to update window width
        def on_canvas_configure(event):
            canvas.itemconfig(canvas.find_all()[0], width=event.width)
        canvas.bind('<Configure>', on_canvas_configure)
        
        canvas.pack(side='left', fill='both', expand=True, padx=20)
        scrollbar.pack(side='right', fill='y')
        
        # Enable mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind("<MouseWheel>", on_mousewheel)
        self.daily_schedule_frame.bind("<MouseWheel>", on_mousewheel)
        
        self.display_daily_schedule()
    
    def navigate_day(self, delta):
        """Navigate to previous or next day"""
        from datetime import timedelta
        self.current_calendar_date += timedelta(days=delta)
        self.daily_date_label.config(text=self.current_calendar_date.strftime("%A, %B %d, %Y"))
        self.display_daily_schedule()
    
    def navigate_to_today(self):
        """Navigate to today"""
        self.current_calendar_date = datetime.now()
        self.daily_date_label.config(text=self.current_calendar_date.strftime("%A, %B %d, %Y"))
        self.display_daily_schedule()
    
    def display_daily_schedule(self):
        """Display hourly schedule for the current day"""
        # Clear existing schedule
        for widget in self.daily_schedule_frame.winfo_children():
            widget.destroy()
        
        # Get meetings for this day
        current_date_str = self.current_calendar_date.strftime("%Y-%m-%d")
        day_meetings = [m for m in self.meetings if m.get('date') == current_date_str]
        
        # Create hourly slots (6 AM to 10 PM)
        for hour in range(6, 23):
            hour_frame = tk.Frame(self.daily_schedule_frame, bg=self.colors['content_bg'], 
                                 relief='solid', borderwidth=1)
            hour_frame.pack(fill='x', padx=10, pady=2)
            
            # Time label
            time_str = f"{hour:02d}:00"
            if hour < 12:
                display_time = f"{hour}:00 AM"
            elif hour == 12:
                display_time = "12:00 PM"
            else:
                display_time = f"{hour-12}:00 PM"
            
            tk.Label(
                hour_frame,
                text=display_time,
                font=('Georgia', 10, 'bold'),
                bg=self.colors['content_bg'],
                fg=self.colors['gold'],
                width=12,
                anchor='w'
            ).pack(side='left', padx=10, pady=10)
            
            # Find meetings in this hour
            hour_meetings = [m for m in day_meetings if m.get('start_time', '').startswith(time_str)]
            
            if hour_meetings:
                meetings_container = tk.Frame(hour_frame, bg=self.colors['content_bg'])
                meetings_container.pack(side='left', fill='both', expand=True, padx=5)
                
                for meeting in hour_meetings:
                    self.create_meeting_mini_card(meetings_container, meeting)
            else:
                tk.Label(
                    hour_frame,
                    text="— Available —",
                    font=('Georgia', 9, 'italic'),
                    bg=self.colors['content_bg'],
                    fg=self.colors['text_dark']
                ).pack(side='left', padx=10)
    
    def create_meeting_mini_card(self, parent, meeting):
        """Create a compact meeting card for daily view"""
        card = tk.Frame(parent, bg=self.colors['card_bg'], relief='raised', borderwidth=2)
        card.pack(fill='x', pady=2)
        
        # Meeting type badge color
        type_colors = {
            'Internal': self.colors['olive_green'],
            'Client': self.colors['gold'],
            'Investor': self.colors['bronze'],
            'Partner': self.colors['warning_gold']
        }
        badge_color = type_colors.get(meeting.get('type', 'Internal'), self.colors['text_dark'])
        
        # Header with time and type
        header = tk.Frame(card, bg=self.colors['card_bg'])
        header.pack(fill='x', padx=10, pady=5)
        
        tk.Label(
            header,
            text=f"⏰ {meeting.get('start_time', '')} - {meeting.get('end_time', '')}",
            font=('Georgia', 9, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light']
        ).pack(side='left')
        
        tk.Label(
            header,
            text=meeting.get('type', 'Meeting'),
            font=('Georgia', 8, 'bold'),
            bg=badge_color,
            fg=self.colors['navy'],
            padx=8,
            pady=2
        ).pack(side='right')
        
        # Title
        tk.Label(
            card,
            text=meeting.get('title', 'Untitled Meeting'),
            font=('Georgia', 11, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['gold'],
            anchor='w'
        ).pack(fill='x', padx=10)
        
        # Location
        if meeting.get('location'):
            tk.Label(
                card,
                text=f"📍 {meeting.get('location')}",
                font=('Georgia', 9),
                bg=self.colors['card_bg'],
                fg=self.colors['text_light'],
                anchor='w'
            ).pack(fill='x', padx=10)
        
        # Attendees
        if meeting.get('attendees'):
            attendees_str = ", ".join(meeting.get('attendees', [])[:3])
            if len(meeting.get('attendees', [])) > 3:
                attendees_str += f" +{len(meeting.get('attendees')) - 3} more"
            tk.Label(
                card,
                text=f"👥 {attendees_str}",
                font=('Georgia', 9),
                bg=self.colors['card_bg'],
                fg=self.colors['text_light'],
                anchor='w'
            ).pack(fill='x', padx=10, pady=(0, 5))
        
        # Action buttons
        btn_frame = tk.Frame(card, bg=self.colors['card_bg'])
        btn_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Button(
            btn_frame,
            text="View",
            font=('Georgia', 8),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=10,
            pady=2,
            cursor='hand2',
            command=lambda: self.view_meeting(meeting)
        ).pack(side='left', padx=2)
        
        tk.Button(
            btn_frame,
            text="Edit",
            font=('Georgia', 8),
            bg=self.colors['content_bg'],
            fg=self.colors['text_light'],
            relief='flat',
            padx=10,
            pady=2,
            cursor='hand2',
            command=lambda: self.edit_meeting(meeting)
        ).pack(side='left', padx=2)
        
        # Status indicator
        status = meeting.get('status', 'Scheduled')
        status_colors = {
            'Scheduled': self.colors['text_light'],
            'Completed': self.colors['olive_green'],
            'Cancelled': self.colors['urgent_red']
        }
        tk.Label(
            btn_frame,
            text=f"● {status}",
            font=('Georgia', 8, 'bold'),
            bg=self.colors['card_bg'],
            fg=status_colors.get(status, self.colors['text_light'])
        ).pack(side='right')
    
    def create_weekly_view_tab(self, parent):
        """Create weekly calendar view"""
        from datetime import timedelta
        
        # Top bar with week navigation
        nav_bar = tk.Frame(parent, bg=self.colors['bg'])
        nav_bar.pack(fill='x', padx=20, pady=15)
        
        tk.Button(
            nav_bar,
            text="◀ Previous Week",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            relief='flat',
            padx=15,
            pady=5,
            cursor='hand2',
            command=lambda: self.navigate_week(-7)
        ).pack(side='left', padx=5)
        
        self.weekly_date_label = tk.Label(
            nav_bar,
            text=self.get_week_range_string(),
            font=('Georgia', 14, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        )
        self.weekly_date_label.pack(side='left', expand=True)
        
        tk.Button(
            nav_bar,
            text="This Week",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=15,
            pady=5,
            cursor='hand2',
            command=lambda: self.navigate_to_this_week()
        ).pack(side='left', padx=5)
        
        tk.Button(
            nav_bar,
            text="Next Week ▶",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            relief='flat',
            padx=15,
            pady=5,
            cursor='hand2',
            command=lambda: self.navigate_week(7)
        ).pack(side='left', padx=5)
        
        # Scrollable weekly grid
        canvas = tk.Canvas(parent, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(parent, orient='vertical', command=canvas.yview)
        self.weekly_schedule_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        self.weekly_schedule_frame.bind(
            '<Configure>',
            lambda e: canvas.configure(scrollregion=canvas.bbox('all'))
        )
        
        canvas.create_window((0, 0), window=self.weekly_schedule_frame, anchor='nw', width=canvas.winfo_width())
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Bind canvas width changes to update window width
        def on_canvas_configure(event):
            canvas.itemconfig(canvas.find_all()[0], width=event.width)
        canvas.bind('<Configure>', on_canvas_configure)
        
        canvas.pack(side='left', fill='both', expand=True, padx=20)
        scrollbar.pack(side='right', fill='y')
        
        # Enable mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind("<MouseWheel>", on_mousewheel)
        self.weekly_schedule_frame.bind("<MouseWheel>", on_mousewheel)
        
        self.display_weekly_schedule()
    
    def get_week_range_string(self):
        """Get string representation of current week range"""
        from datetime import timedelta
        # Get Monday of current week
        monday = self.current_calendar_date - timedelta(days=self.current_calendar_date.weekday())
        sunday = monday + timedelta(days=6)
        return f"{monday.strftime('%b %d')} - {sunday.strftime('%b %d, %Y')}"
    
    def navigate_week(self, delta_days):
        """Navigate to previous or next week"""
        from datetime import timedelta
        self.current_calendar_date += timedelta(days=delta_days)
        self.weekly_date_label.config(text=self.get_week_range_string())
        self.display_weekly_schedule()
    
    def navigate_to_this_week(self):
        """Navigate to current week"""
        self.current_calendar_date = datetime.now()
        self.weekly_date_label.config(text=self.get_week_range_string())
        self.display_weekly_schedule()
    
    def display_weekly_schedule(self):
        """Display 7-day grid with all meetings"""
        from datetime import timedelta
        
        # Clear existing schedule
        for widget in self.weekly_schedule_frame.winfo_children():
            widget.destroy()
        
        # Get Monday of current week
        monday = self.current_calendar_date - timedelta(days=self.current_calendar_date.weekday())
        
        # Create 7-day grid
        for day_offset in range(7):
            current_day = monday + timedelta(days=day_offset)
            current_day_str = current_day.strftime("%Y-%m-%d")
            
            # Day frame
            day_frame = tk.Frame(self.weekly_schedule_frame, bg=self.colors['content_bg'],
                                relief='solid', borderwidth=2)
            day_frame.pack(fill='x', padx=10, pady=5)
            
            # Day header
            is_today = current_day.date() == datetime.now().date()
            header_bg = self.colors['gold'] if is_today else self.colors['card_bg']
            header_fg = self.colors['navy'] if is_today else self.colors['text_light']
            
            header = tk.Frame(day_frame, bg=header_bg)
            header.pack(fill='x')
            
            tk.Label(
                header,
                text=current_day.strftime("%A, %B %d"),
                font=('Georgia', 12, 'bold'),
                bg=header_bg,
                fg=header_fg,
                pady=10
            ).pack()
            
            # Get meetings for this day
            day_meetings = [m for m in self.meetings if m.get('date') == current_day_str]
            
            if day_meetings:
                # Sort by start time
                day_meetings.sort(key=lambda x: x.get('start_time', ''))
                
                for meeting in day_meetings:
                    self.create_meeting_mini_card(day_frame, meeting)
            else:
                tk.Label(
                    day_frame,
                    text="No meetings scheduled",
                    font=('Georgia', 10, 'italic'),
                    bg=self.colors['content_bg'],
                    fg=self.colors['text_dark'],
                    pady=20
                ).pack()
    
    def create_monthly_view_tab(self, parent):
        """Create monthly calendar grid view"""
        # Top bar with month navigation
        nav_bar = tk.Frame(parent, bg=self.colors['bg'])
        nav_bar.pack(fill='x', padx=20, pady=15)
        
        tk.Button(
            nav_bar,
            text="◀ Previous Month",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            relief='flat',
            padx=15,
            pady=5,
            cursor='hand2',
            command=lambda: self.navigate_month(-1)
        ).pack(side='left', padx=5)
        
        self.monthly_date_label = tk.Label(
            nav_bar,
            text=self.current_calendar_date.strftime("%B %Y"),
            font=('Georgia', 14, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        )
        self.monthly_date_label.pack(side='left', expand=True)
        
        tk.Button(
            nav_bar,
            text="This Month",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=15,
            pady=5,
            cursor='hand2',
            command=lambda: self.navigate_to_this_month()
        ).pack(side='left', padx=5)
        
        tk.Button(
            nav_bar,
            text="Next Month ▶",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            relief='flat',
            padx=15,
            pady=5,
            cursor='hand2',
            command=lambda: self.navigate_month(1)
        ).pack(side='left', padx=5)
        
        # Scrollable monthly grid
        canvas = tk.Canvas(parent, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(parent, orient='vertical', command=canvas.yview)
        self.monthly_calendar_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        self.monthly_calendar_frame.bind(
            '<Configure>',
            lambda e: canvas.configure(scrollregion=canvas.bbox('all'))
        )
        
        canvas.create_window((0, 0), window=self.monthly_calendar_frame, anchor='nw', width=canvas.winfo_width())
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Bind canvas width changes to update window width
        def on_canvas_configure(event):
            canvas.itemconfig(canvas.find_all()[0], width=event.width)
        canvas.bind('<Configure>', on_canvas_configure)
        
        canvas.pack(side='left', fill='both', expand=True, padx=20)
        scrollbar.pack(side='right', fill='y')
        
        # Enable mouse wheel scrolling - store canvas for later use
        self.monthly_canvas = canvas
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        # Bind to canvas and frame
        canvas.bind("<MouseWheel>", on_mousewheel)
        self.monthly_calendar_frame.bind("<MouseWheel>", on_mousewheel)
        
        # Store the scroll function for binding to child widgets
        self.monthly_scroll_func = on_mousewheel
        
        self.display_monthly_calendar()
    
    def navigate_month(self, delta):
        """Navigate to previous or next month"""
        from datetime import timedelta
        # Move to first day of current month, then add/subtract months
        year = self.current_calendar_date.year
        month = self.current_calendar_date.month + delta
        
        if month > 12:
            month = 1
            year += 1
        elif month < 1:
            month = 12
            year -= 1
        
        self.current_calendar_date = self.current_calendar_date.replace(year=year, month=month, day=1)
        self.monthly_date_label.config(text=self.current_calendar_date.strftime("%B %Y"))
        self.display_monthly_calendar()
    
    def navigate_to_this_month(self):
        """Navigate to current month"""
        self.current_calendar_date = datetime.now()
        self.monthly_date_label.config(text=self.current_calendar_date.strftime("%B %Y"))
        self.display_monthly_calendar()
    
    def display_monthly_calendar(self):
        """Display modern monthly calendar grid - Android/Microsoft style"""
        import calendar
        from datetime import timedelta
        
        # Clear existing calendar
        for widget in self.monthly_calendar_frame.winfo_children():
            widget.destroy()
        
        year = self.current_calendar_date.year
        month = self.current_calendar_date.month
        
        # Get holidays for this year
        holidays = self.get_holidays(year)
        
        # Calendar container with padding
        cal_container = tk.Frame(self.monthly_calendar_frame, bg=self.colors['bg'])
        cal_container.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Create day headers - Greek Pantheon theme
        day_headers = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        header_frame = tk.Frame(cal_container, bg=self.colors['bg'])
        header_frame.pack(fill='x', pady=(0, 3))
        
        for day_name in day_headers:
            header_cell = tk.Frame(header_frame, bg=self.colors['midnight'], relief='flat')
            header_cell.pack(side='left', fill='both', expand=True, padx=1)
            
            tk.Label(
                header_cell,
                text=day_name[:3].upper(),
                font=('Garamond', 11, 'bold'),
                bg=self.colors['midnight'],
                fg=self.colors['gold'],
                pady=10
            ).pack()
        
        # Get calendar for this month
        cal = calendar.monthcalendar(year, month)
        
        # Create grid of days - larger, cleaner cells
        for week_idx, week in enumerate(cal):
            week_frame = tk.Frame(cal_container, bg=self.colors['bg'])
            week_frame.pack(fill='both', expand=True, pady=2)
            
            for day_idx, day in enumerate(week):
                # Create day cell frame
                day_cell_container = tk.Frame(week_frame, bg=self.colors['bg'])
                day_cell_container.pack(side='left', fill='both', expand=True, padx=2)
                
                if day == 0:
                    # Empty day
                    tk.Frame(day_cell_container, bg=self.colors['sidebar_bg'], 
                            relief='flat', height=135).pack(fill='both', expand=True)
                else:
                    # Create day cell
                    day_date = datetime(year, month, day)
                    day_date_str = day_date.strftime("%Y-%m-%d")
                    
                    is_today = day_date.date() == datetime.now().date()
                    is_weekend = day_idx >= 5
                    
                    # Greek Pantheon color scheme - dark elegant
                    if is_today:
                        cell_bg = self.colors['gold']
                        day_fg = self.colors['navy']
                        border_color = self.colors['gold']
                        border_width = 3
                    elif is_weekend:
                        cell_bg = self.colors['sidebar_bg']
                        day_fg = self.colors['text_dark']
                        border_color = self.colors['border_subtle']
                        border_width = 1
                    else:
                        cell_bg = self.colors['content_bg']
                        day_fg = self.colors['cream']
                        border_color = self.colors['border_subtle']
                        border_width = 1
                    
                    day_cell = tk.Frame(day_cell_container, bg=cell_bg, relief='solid', 
                                       borderwidth=border_width, 
                                       highlightbackground=border_color,
                                       highlightthickness=0,
                                       height=135)
                    day_cell.pack(fill='both', expand=True)
                    day_cell.pack_propagate(False)
                    
                    # Day number
                    day_header = tk.Frame(day_cell, bg=cell_bg)
                    day_header.pack(fill='x', anchor='n', pady=(6, 3))
                    
                    tk.Label(
                        day_header,
                        text=str(day),
                        font=('Garamond', 18, 'bold'),
                        bg=cell_bg,
                        fg=day_fg
                    ).pack(side='left', padx=10)
                    
                    # Get meetings for this day
                    day_meetings = [m for m in self.meetings if m.get('date') == day_date_str]
                    day_meetings.sort(key=lambda x: x.get('start_time', ''))
                    
                    # Check for holiday
                    holiday_name = holidays.get(day_date_str)
                    
                    # Quick add button
                    add_btn = tk.Label(
                        day_header,
                        text="+ Add",
                        font=('Garamond', 9),
                        bg=cell_bg,
                        fg=self.colors['gold'] if not is_today else self.colors['navy'],
                        cursor='hand2'
                    )
                    add_btn.pack(side='right', padx=10)
                    add_btn.bind('<Button-1>', lambda e, d=day_date_str: self.quick_add_meeting(d))
                    
                    # Hover effect
                    if not is_today:
                        add_btn.bind('<Enter>', lambda e, btn=add_btn: btn.config(fg=self.colors['bronze']))
                        add_btn.bind('<Leave>', lambda e, btn=add_btn: btn.config(fg=self.colors['gold']))
                    
                    # Display holiday if exists
                    if holiday_name:
                        holiday_label = tk.Label(
                            day_cell,
                            text=f"🎉 {holiday_name}",
                            font=('Garamond', 9, 'bold italic'),
                            bg=cell_bg,
                            fg=self.colors['urgent_red'] if not is_today else self.colors['navy'],
                            wraplength=120,
                            justify='left'
                        )
                        holiday_label.pack(anchor='w', padx=10, pady=(0, 3))
                    
                    # Show meetings - modern card style
                    if day_meetings:
                        meetings_container = tk.Frame(day_cell, bg=cell_bg)
                        meetings_container.pack(fill='both', expand=True, padx=5, pady=(0, 5))
                        
                        for i, meeting in enumerate(day_meetings[:3]):  # Max 3 visible
                            # Type colors - vibrant but professional
                            type_colors = {
                                'Internal': '#4CAF50',    # Green
                                'Client': '#FF9800',      # Orange
                                'Investor': '#E91E63',    # Pink
                                'Partner': '#9C27B0'      # Purple
                            }
                            accent_color = type_colors.get(meeting.get('type', 'Internal'), self.colors['gold'])
                            
                            # Meeting card - dark theme matching app
                            meeting_card = tk.Frame(meetings_container, bg=self.colors['card_bg'], 
                                                   relief='flat', height=30)
                            meeting_card.pack(fill='x', pady=2, padx=3)
                            meeting_card.pack_propagate(False)
                            
                            # Left accent bar
                            accent_bar = tk.Frame(meeting_card, bg=accent_color, width=4)
                            accent_bar.pack(side='left', fill='y')
                            
                            # Content frame
                            content = tk.Frame(meeting_card, bg=self.colors['card_bg'])
                            content.pack(side='left', fill='both', expand=True, padx=8, pady=4)
                            
                            # Time with icon
                            time_str = meeting.get('start_time', '')[:5]
                            tk.Label(
                                content,
                                text=f"⏰ {time_str}",
                                font=('Garamond', 9, 'bold'),
                                bg=self.colors['card_bg'],
                                fg=accent_color
                            ).pack(side='left', padx=(0, 8))
                            
                            # Title
                            title = meeting.get('title', 'Meeting')
                            max_len = 18
                            if len(title) > max_len:
                                title = title[:max_len] + '…'
                            
                            title_label = tk.Label(
                                content,
                                text=title,
                                font=('Garamond', 10),
                                bg=self.colors['card_bg'],
                                fg=self.colors['text_light'],
                                anchor='w'
                            )
                            title_label.pack(side='left', fill='x', expand=True)
                            
                            # Make clickable with hover
                            def on_enter(e, card=meeting_card):
                                card.config(bg=self.colors['card_highlight'])
                                for child in card.winfo_children():
                                    if isinstance(child, tk.Frame) and child != accent_bar:
                                        child.config(bg=self.colors['card_highlight'])
                                        for subchild in child.winfo_children():
                                            if isinstance(subchild, tk.Label):
                                                subchild.config(bg=self.colors['card_highlight'])
                            
                            def on_leave(e, card=meeting_card):
                                card.config(bg=self.colors['card_bg'])
                                for child in card.winfo_children():
                                    if isinstance(child, tk.Frame) and child != accent_bar:
                                        child.config(bg=self.colors['card_bg'])
                                        for subchild in child.winfo_children():
                                            if isinstance(subchild, tk.Label):
                                                subchild.config(bg=self.colors['card_bg'])
                            
                            meeting_card.bind('<Enter>', on_enter)
                            meeting_card.bind('<Leave>', on_leave)
                            meeting_card.bind('<Button-1>', lambda e, m=meeting: self.view_meeting(m))
                            meeting_card.bind('<Button-3>', lambda e, m=meeting: self.quick_edit_meeting(m))
                            content.bind('<Button-1>', lambda e, m=meeting: self.view_meeting(m))
                            content.bind('<Button-3>', lambda e, m=meeting: self.quick_edit_meeting(m))
                            title_label.bind('<Button-1>', lambda e, m=meeting: self.view_meeting(m))
                            title_label.bind('<Button-3>', lambda e, m=meeting: self.quick_edit_meeting(m))
                            
                            for widget in [meeting_card, content, title_label]:
                                widget.config(cursor='hand2')
                        
                        # Show count if more meetings - modern link style
                        if len(day_meetings) > 3:
                            more_label = tk.Label(
                                meetings_container,
                                text=f"View all {len(day_meetings)} meetings →",
                                font=('Garamond', 9, 'italic'),
                                bg=cell_bg,
                                fg=self.colors['gold'],
                                cursor='hand2'
                            )
                            more_label.pack(anchor='center', pady=4)
                            more_label.bind('<Button-1>', lambda e, d=day_date_str: self.show_day_meetings(d))
                            more_label.bind('<Enter>', lambda e, lbl=more_label: lbl.config(fg=self.colors['bronze']))
                            more_label.bind('<Leave>', lambda e, lbl=more_label: lbl.config(fg=self.colors['gold']))
        
        # Bind mouse wheel to all child widgets recursively
        self.bind_mousewheel_recursive(self.monthly_calendar_frame)
    
    def bind_mousewheel_recursive(self, widget):
        """Recursively bind mouse wheel to widget and all children"""
        if hasattr(self, 'monthly_scroll_func'):
            try:
                widget.bind("<MouseWheel>", self.monthly_scroll_func)
            except:
                pass
            
            # Bind to all children
            for child in widget.winfo_children():
                self.bind_mousewheel_recursive(child)
    
    def quick_add_meeting(self, date_str):
        """Quick add meeting for specific date"""
        # Switch to Schedule Meeting tab and pre-fill date
        self.show_calendar()
        # TODO: Add logic to switch to schedule tab and pre-fill date
        messagebox.showinfo("Quick Add", f"Opening schedule form for {date_str}")
    
    def quick_edit_meeting(self, meeting):
        """Quick edit meeting via right-click"""
        # Create context menu
        menu = tk.Menu(self.root, tearoff=0, 
                      bg=self.colors['card_bg'],
                      fg=self.colors['text_light'],
                      activebackground=self.colors['gold'],
                      activeforeground=self.colors['navy'])
        
        menu.add_command(label="View Details", command=lambda: self.view_meeting(meeting))
        menu.add_command(label="Edit Meeting", command=lambda: self.edit_meeting(meeting))
        menu.add_command(label="Mark Completed", command=lambda: self.mark_meeting_completed(meeting['id']))
        menu.add_separator()
        menu.add_command(label="Delete Meeting", command=lambda: self.delete_meeting(meeting['id']))
        
        # Show menu at cursor position
        try:
            menu.tk_popup(self.root.winfo_pointerx(), self.root.winfo_pointery())
        finally:
            menu.grab_release()
    
    def show_day_meetings(self, date_str):
        """Show all meetings for a specific day"""
        day_meetings = [m for m in self.meetings if m.get('date') == date_str]
        
        if not day_meetings:
            return
        
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Meetings - {date_str}")
        dialog.geometry("600x500")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        
        # Title
        tk.Label(
            dialog,
            text=f"All Meetings - {date_str}",
            font=('Georgia', 14, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(pady=15)
        
        # Scrollable list
        canvas = tk.Canvas(dialog, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(dialog, orient='vertical', command=canvas.yview)
        meetings_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        meetings_frame.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.create_window((0, 0), window=meetings_frame, anchor='nw', width=550)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True, padx=20)
        scrollbar.pack(side='right', fill='y')
        
        # Display all meetings
        for meeting in sorted(day_meetings, key=lambda x: x.get('start_time', '')):
            self.create_meeting_mini_card(meetings_frame, meeting)
        
        tk.Button(dialog, text="Close", font=('Georgia', 11), bg=self.colors['card_bg'],
                 fg=self.colors['text_light'], relief='flat', padx=20, pady=8,
                 cursor='hand2', command=dialog.destroy).pack(pady=15)
    
    def create_schedule_meeting_tab(self, parent):
        """Create the schedule meeting form tab"""
        # Scrollable form
        canvas = tk.Canvas(parent, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(parent, orient='vertical', command=canvas.yview)
        form_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        form_frame.bind(
            '<Configure>',
            lambda e: canvas.configure(scrollregion=canvas.bbox('all'))
        )
        
        canvas.create_window((0, 0), window=form_frame, anchor='nw', width=canvas.winfo_width())
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Bind canvas width changes to update window width
        def on_canvas_configure(event):
            canvas.itemconfig(canvas.find_all()[0], width=event.width)
        canvas.bind('<Configure>', on_canvas_configure)
        
        canvas.pack(side='left', fill='both', expand=True, padx=40, pady=20)
        scrollbar.pack(side='right', fill='y')
        
        # Enable mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind("<MouseWheel>", on_mousewheel)
        form_frame.bind("<MouseWheel>", on_mousewheel)
        
        # Title
        tk.Label(
            form_frame,
            text="📅 Schedule New Meeting",
            font=('Georgia', 16, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(pady=20)
        
        # Form fields dictionary
        fields = {}
        
        # Meeting Title
        tk.Label(form_frame, text="Meeting Title *", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['title'] = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                                   fg=self.colors['text_light'], insertbackground=self.colors['gold'], width=50)
        fields['title'].pack(fill='x', pady=(0, 10))
        self.add_entry_context_menu(fields['title'])
        
        # Date
        tk.Label(form_frame, text="Date (YYYY-MM-DD) *", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['date'] = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                                 fg=self.colors['text_light'], insertbackground=self.colors['gold'], width=30)
        fields['date'].pack(anchor='w', pady=(0, 10))
        fields['date'].insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.add_entry_context_menu(fields['date'])
        
        # Time row
        time_frame = tk.Frame(form_frame, bg=self.colors['bg'])
        time_frame.pack(fill='x', pady=(10, 10))
        
        # Start time
        start_frame = tk.Frame(time_frame, bg=self.colors['bg'])
        start_frame.pack(side='left', padx=(0, 20))
        tk.Label(start_frame, text="Start Time (HH:MM) *", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        fields['start_time'] = tk.Entry(start_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                                       fg=self.colors['text_light'], insertbackground=self.colors['gold'], width=15)
        fields['start_time'].pack(anchor='w')
        fields['start_time'].insert(0, "09:00")
        self.add_entry_context_menu(fields['start_time'])
        
        # End time
        end_frame = tk.Frame(time_frame, bg=self.colors['bg'])
        end_frame.pack(side='left')
        tk.Label(end_frame, text="End Time (HH:MM) *", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(0, 5))
        fields['end_time'] = tk.Entry(end_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                                     fg=self.colors['text_light'], insertbackground=self.colors['gold'], width=15)
        fields['end_time'].pack(anchor='w')
        fields['end_time'].insert(0, "10:00")
        self.add_entry_context_menu(fields['end_time'])
        
        # Meeting Type
        tk.Label(form_frame, text="Meeting Type", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['type'] = ttk.Combobox(form_frame, values=['Internal', 'Client', 'Investor', 'Partner', 'Other'],
                                     state='readonly', width=25, font=('Georgia', 11))
        fields['type'].set('Internal')
        fields['type'].pack(anchor='w', pady=(0, 10))
        
        # Location
        tk.Label(form_frame, text="Location", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['location'] = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                                     fg=self.colors['text_light'], insertbackground=self.colors['gold'], width=50)
        fields['location'].pack(fill='x', pady=(0, 10))
        self.add_entry_context_menu(fields['location'])
        
        # Attendees
        tk.Label(form_frame, text="Attendees (comma-separated)", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['attendees'] = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                                      fg=self.colors['text_light'], insertbackground=self.colors['gold'], width=50)
        fields['attendees'].pack(fill='x', pady=(0, 10))
        self.add_entry_context_menu(fields['attendees'])
        
        # Agenda
        tk.Label(form_frame, text="Agenda", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['agenda'] = tk.Text(form_frame, height=4, font=('Georgia', 10), bg=self.colors['content_bg'],
                                  fg=self.colors['text_light'], insertbackground=self.colors['gold'], wrap='word')
        fields['agenda'].pack(fill='x', pady=(0, 10))
        self.add_text_context_menu(fields['agenda'])
        
        # Notes
        tk.Label(form_frame, text="Notes", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['notes'] = tk.Text(form_frame, height=4, font=('Georgia', 10), bg=self.colors['content_bg'],
                                 fg=self.colors['text_light'], insertbackground=self.colors['gold'], wrap='word')
        fields['notes'].pack(fill='x', pady=(0, 10))
        self.add_text_context_menu(fields['notes'])
        
        # Related Venture
        tk.Label(form_frame, text="Related Venture", font=('Georgia', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['venture'] = tk.Entry(form_frame, font=('Georgia', 11), bg=self.colors['content_bg'],
                                    fg=self.colors['text_light'], insertbackground=self.colors['gold'], width=50)
        fields['venture'].pack(fill='x', pady=(0, 10))
        self.add_entry_context_menu(fields['venture'])
        
        # Recurring
        fields['recurring'] = tk.BooleanVar()
        tk.Checkbutton(
            form_frame,
            text="Recurring Meeting",
            variable=fields['recurring'],
            font=('Georgia', 11),
            bg=self.colors['bg'],
            fg=self.colors['text_light'],
            selectcolor=self.colors['content_bg'],
            activebackground=self.colors['bg'],
            activeforeground=self.colors['gold']
        ).pack(anchor='w', pady=10)
        
        # Buttons
        btn_frame = tk.Frame(form_frame, bg=self.colors['bg'])
        btn_frame.pack(pady=30)
        
        def save_meeting():
            import uuid
            
            title = fields['title'].get().strip()
            date = fields['date'].get().strip()
            start_time = fields['start_time'].get().strip()
            end_time = fields['end_time'].get().strip()
            
            if not title or not date or not start_time or not end_time:
                messagebox.showerror("Error", "Please fill in all required fields (Title, Date, Times)!")
                return
            
            # Parse attendees
            attendees_str = fields['attendees'].get().strip()
            attendees = [a.strip() for a in attendees_str.split(',')] if attendees_str else []
            
            meeting_data = {
                'id': str(uuid.uuid4()),
                'title': title,
                'date': date,
                'start_time': start_time,
                'end_time': end_time,
                'type': fields['type'].get(),
                'location': fields['location'].get().strip(),
                'attendees': attendees,
                'agenda': fields['agenda'].get('1.0', 'end-1c').strip(),
                'notes': fields['notes'].get('1.0', 'end-1c').strip(),
                'venture': fields['venture'].get().strip(),
                'recurring': fields['recurring'].get(),
                'status': 'Scheduled'
            }
            
            self.meetings.append(meeting_data)
            self.save_meetings()
            
            # Clear form
            fields['title'].delete(0, 'end')
            fields['location'].delete(0, 'end')
            fields['attendees'].delete(0, 'end')
            fields['agenda'].delete('1.0', 'end')
            fields['notes'].delete('1.0', 'end')
            fields['venture'].delete(0, 'end')
            fields['recurring'].set(False)
            
            messagebox.showinfo("Success", "Meeting scheduled successfully!")
        
        tk.Button(
            btn_frame,
            text="📅 Schedule Meeting",
            font=('Georgia', 12, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            relief='flat',
            padx=30,
            pady=10,
            cursor='hand2',
            command=save_meeting
        ).pack(side='left', padx=10)
        
        tk.Button(
            btn_frame,
            text="Clear Form",
            font=('Georgia', 12),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            relief='flat',
            padx=30,
            pady=10,
            cursor='hand2',
            command=lambda: self.show_calendar()
        ).pack(side='left', padx=10)
    
    def view_meeting(self, meeting):
        """View meeting details in a dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Meeting Details")
        dialog.geometry("600x700")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Title
        tk.Label(
            dialog,
            text=meeting.get('title', 'Untitled Meeting'),
            font=('Georgia', 16, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(pady=20)
        
        # Details frame
        details_frame = tk.Frame(dialog, bg=self.colors['content_bg'], relief='raised', borderwidth=2)
        details_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        def add_detail(label, value):
            row = tk.Frame(details_frame, bg=self.colors['content_bg'])
            row.pack(fill='x', padx=20, pady=8)
            tk.Label(row, text=f"{label}:", font=('Georgia', 11, 'bold'),
                    bg=self.colors['content_bg'], fg=self.colors['gold'], width=15, anchor='w').pack(side='left')
            tk.Label(row, text=value, font=('Georgia', 11),
                    bg=self.colors['content_bg'], fg=self.colors['text_light'], anchor='w').pack(side='left')
        
        add_detail("Date", meeting.get('date', ''))
        add_detail("Time", f"{meeting.get('start_time', '')} - {meeting.get('end_time', '')}")
        add_detail("Type", meeting.get('type', ''))
        add_detail("Location", meeting.get('location', 'N/A'))
        add_detail("Status", meeting.get('status', 'Scheduled'))
        
        if meeting.get('attendees'):
            tk.Label(details_frame, text="Attendees:", font=('Georgia', 11, 'bold'),
                    bg=self.colors['content_bg'], fg=self.colors['gold']).pack(anchor='w', padx=20, pady=(15, 5))
            for attendee in meeting.get('attendees', []):
                tk.Label(details_frame, text=f"  • {attendee}", font=('Georgia', 10),
                        bg=self.colors['content_bg'], fg=self.colors['text_light']).pack(anchor='w', padx=30)
        
        if meeting.get('agenda'):
            tk.Label(details_frame, text="Agenda:", font=('Georgia', 11, 'bold'),
                    bg=self.colors['content_bg'], fg=self.colors['gold']).pack(anchor='w', padx=20, pady=(15, 5))
            tk.Label(details_frame, text=meeting.get('agenda', ''), font=('Georgia', 10),
                    bg=self.colors['content_bg'], fg=self.colors['text_light'], wraplength=500,
                    justify='left').pack(anchor='w', padx=30, pady=5)
        
        if meeting.get('notes'):
            tk.Label(details_frame, text="Notes:", font=('Georgia', 11, 'bold'),
                    bg=self.colors['content_bg'], fg=self.colors['gold']).pack(anchor='w', padx=20, pady=(15, 5))
            tk.Label(details_frame, text=meeting.get('notes', ''), font=('Georgia', 10),
                    bg=self.colors['content_bg'], fg=self.colors['text_light'], wraplength=500,
                    justify='left').pack(anchor='w', padx=30, pady=5)
        
        # Action buttons
        btn_frame = tk.Frame(dialog, bg=self.colors['bg'])
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Edit Meeting", font=('Georgia', 11, 'bold'),
                 bg=self.colors['gold'], fg=self.colors['navy'], relief='flat',
                 padx=20, pady=8, cursor='hand2',
                 command=lambda: [dialog.destroy(), self.edit_meeting(meeting)]).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="Mark Completed", font=('Georgia', 11),
                 bg=self.colors['olive_green'], fg=self.colors['text_light'], relief='flat',
                 padx=20, pady=8, cursor='hand2',
                 command=lambda: [self.mark_meeting_completed(meeting['id']), dialog.destroy()]).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="Delete", font=('Georgia', 11),
                 bg=self.colors['urgent_red'], fg=self.colors['text_light'], relief='flat',
                 padx=20, pady=8, cursor='hand2',
                 command=lambda: [self.delete_meeting(meeting['id']), dialog.destroy()]).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="Close", font=('Georgia', 11), bg=self.colors['card_bg'],
                 fg=self.colors['text_light'], relief='flat', padx=20, pady=8,
                 cursor='hand2', command=dialog.destroy).pack(side='left', padx=5)
    
    def edit_meeting(self, meeting):
        """Edit an existing meeting"""
        # For now, open schedule tab and pre-fill - in production would create edit dialog
        messagebox.showinfo("Edit Meeting", f"Editing: {meeting.get('title', '')}\n\nNote: Full edit dialog coming soon. For now, delete and recreate the meeting.")
    
    def mark_meeting_completed(self, meeting_id):
        """Mark a meeting as completed"""
        for meeting in self.meetings:
            if meeting['id'] == meeting_id:
                meeting['status'] = 'Completed'
                break
        self.save_meetings()
        messagebox.showinfo("Updated", "Meeting marked as completed!")
        self.show_calendar()
    
    def delete_meeting(self, meeting_id):
        """Delete a meeting"""
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this meeting?"):
            self.meetings = [m for m in self.meetings if m['id'] != meeting_id]
            self.save_meetings()
            messagebox.showinfo("Deleted", "Meeting deleted successfully!")
            self.show_calendar()
    
    def quick_schedule_meeting(self, contact):
        """Quick schedule a meeting with a contact (opens calendar with pre-filled attendee)"""
        # Switch to calendar section and pre-select the contact
        self.show_calendar()
        messagebox.showinfo("Schedule Meeting", 
                          f"Calendar opened!\n\nTo schedule a meeting with {contact['name']}:\n" +
                          f"1. Go to the 'Schedule Meeting' tab\n" +
                          f"2. Add '{contact['name']}' to the Attendees field\n\n" +
                          f"Email: {contact.get('email', 'N/A')}")
    
    # ===== OPERATIONS MANAGEMENT (Employees, Charities, Inventory, Assets) =====
    
    def create_employee_card(self, parent, employee):
        """Create an employee card"""
        card = tk.Frame(parent, bg=self.colors['card_bg'], relief='raised', borderwidth=1)
        card.pack(fill='x', padx=10, pady=5)
        
        # Employee info
        info_frame = tk.Frame(card, bg=self.colors['card_bg'])
        info_frame.pack(side='left', fill='both', expand=True, padx=15, pady=10)
        
        tk.Label(
            info_frame,
            text=employee.get('name', 'N/A'),
            font=('Georgia', 13, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['gold']
        ).pack(anchor='w')
        
        tk.Label(
            info_frame,
            text=f"Role: {employee.get('role', 'N/A')} | Hire Date: {employee.get('hire_date', 'N/A')}",
            font=('Georgia', 10),
            bg=self.colors['card_bg'],
            fg=self.colors['text_dark']
        ).pack(anchor='w')
        
        if employee.get('email'):
            tk.Label(
                info_frame,
                text=f"📧 {employee['email']}",
                font=('Georgia', 9),
                bg=self.colors['card_bg'],
                fg=self.colors['text_dark']
            ).pack(anchor='w')
        
        # Action buttons
        button_frame = tk.Frame(card, bg=self.colors['card_bg'])
        button_frame.pack(side='right', padx=15, pady=10)
        
        tk.Button(
            button_frame,
            text="✏️ Edit",
            font=('Georgia', 9),
            bg=self.colors['navy'],
            fg=self.colors['text_light'],
            padx=10,
            pady=3,
            cursor='hand2',
            command=lambda: self.edit_employee(employee)
        ).pack(side='left', padx=2)
        
        tk.Button(
            button_frame,
            text="🗑️ Delete",
            font=('Georgia', 9),
            bg='#8B0000',
            fg=self.colors['text_light'],
            padx=10,
            pady=3,
            cursor='hand2',
            command=lambda: self.delete_employee(employee)
        ).pack(side='left', padx=2)
    
    def add_employee(self):
        """Add a new employee"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Employee")
        dialog.geometry("500x700")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(
            dialog,
            text="➕ Add New Employee",
            font=('Georgia', 16, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(pady=20)
        
        # Form
        form = tk.Frame(dialog, bg=self.colors['bg'])
        form.pack(fill='both', expand=True, padx=40, pady=20)
        
        fields = {}
        
        # Name
        tk.Label(form, text="Name:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['name'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['name'].pack(fill='x', pady=(0, 10))
        
        # Role
        tk.Label(form, text="Role/Position:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['role'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['role'].pack(fill='x', pady=(0, 10))
        
        # Email
        tk.Label(form, text="Email:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['email'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['email'].pack(fill='x', pady=(0, 10))
        
        # Phone
        tk.Label(form, text="Phone:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['phone'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['phone'].pack(fill='x', pady=(0, 10))
        
        # Hire Date
        tk.Label(form, text="Hire Date:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['hire_date'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['hire_date'].pack(fill='x', pady=(0, 10))
        fields['hire_date'].insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Notes
        tk.Label(form, text="Notes:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['notes'] = tk.Text(form, font=('Georgia', 10), bg=self.colors['content_bg'], fg=self.colors['text_light'], height=4)
        fields['notes'].pack(fill='x', pady=(0, 10))
        
        def save():
            employee = {
                'id': len(self.employees) + 1,
                'name': fields['name'].get(),
                'role': fields['role'].get(),
                'email': fields['email'].get(),
                'phone': fields['phone'].get(),
                'hire_date': fields['hire_date'].get(),
                'notes': fields['notes'].get('1.0', 'end-1c')
            }
            
            if not employee['name']:
                messagebox.showwarning("Missing Info", "Please enter employee name")
                return
            
            self.employees.append(employee)
            
            # Save to file
            operations_dir = self.base_dir / "operations"
            operations_dir.mkdir(exist_ok=True)
            with open(operations_dir / "employees.json", 'w') as f:
                json.dump(self.employees, f, indent=2)
            
            dialog.destroy()
            self.show_operations()
        
        # Buttons
        button_frame = tk.Frame(dialog, bg=self.colors['bg'])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="✓ Save",
            font=('Georgia', 12, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            padx=30,
            pady=10,
            cursor='hand2',
            command=save
        ).pack(side='left', padx=10)
        
        tk.Button(
            button_frame,
            text="Cancel",
            font=('Georgia', 12),
            bg=self.colors['navy'],
            fg=self.colors['text_light'],
            padx=30,
            pady=10,
            cursor='hand2',
            command=dialog.destroy
        ).pack(side='left', padx=10)
    
    def edit_employee(self, employee):
        """Edit an existing employee"""
        # Similar to add_employee but pre-fill fields
        messagebox.showinfo("Edit Employee", "Edit functionality - to be implemented")
    
    def delete_employee(self, employee):
        """Delete an employee"""
        if messagebox.askyesno("Delete Employee", f"Delete {employee['name']}?"):
            self.employees.remove(employee)
            operations_dir = self.base_dir / "operations"
            with open(operations_dir / "employees.json", 'w') as f:
                json.dump(self.employees, f, indent=2)
            self.show_operations()
    
    def create_charity_card(self, parent, charity):
        """Create a charity donation card"""
        card = tk.Frame(parent, bg=self.colors['card_bg'], relief='raised', borderwidth=1)
        card.pack(fill='x', padx=10, pady=5)
        
        info_frame = tk.Frame(card, bg=self.colors['card_bg'])
        info_frame.pack(side='left', fill='both', expand=True, padx=15, pady=10)
        
        tk.Label(
            info_frame,
            text=charity.get('organization', 'N/A'),
            font=('Georgia', 13, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['gold']
        ).pack(anchor='w')
        
        tk.Label(
            info_frame,
            text=f"Amount: ${charity.get('amount', 0):,.2f} | Date: {charity.get('date', 'N/A')}",
            font=('Georgia', 10),
            bg=self.colors['card_bg'],
            fg=self.colors['text_dark']
        ).pack(anchor='w')
        
        button_frame = tk.Frame(card, bg=self.colors['card_bg'])
        button_frame.pack(side='right', padx=15, pady=10)
        
        tk.Button(
            button_frame,
            text="🗑️ Delete",
            font=('Georgia', 9),
            bg='#8B0000',
            fg=self.colors['text_light'],
            padx=10,
            pady=3,
            cursor='hand2',
            command=lambda: self.delete_charity(charity)
        ).pack(side='left', padx=2)
    
    def add_charity(self):
        """Add a charity donation"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Charity Donation")
        dialog.geometry("500x600")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(
            dialog,
            text="➕ Add Charity Donation",
            font=('Georgia', 16, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(pady=20)
        
        # Form
        form = tk.Frame(dialog, bg=self.colors['bg'])
        form.pack(fill='both', expand=True, padx=40, pady=20)
        
        fields = {}
        
        # Organization
        tk.Label(form, text="Organization Name:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['organization'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['organization'].pack(fill='x', pady=(0, 10))
        
        # Amount
        tk.Label(form, text="Donation Amount ($):", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['amount'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['amount'].pack(fill='x', pady=(0, 10))
        
        # Date
        tk.Label(form, text="Date:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['date'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['date'].pack(fill='x', pady=(0, 10))
        fields['date'].insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Purpose
        tk.Label(form, text="Purpose:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['purpose'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['purpose'].pack(fill='x', pady=(0, 10))
        
        # Tax Receipt
        fields['tax_receipt'] = tk.BooleanVar()
        tk.Checkbutton(
            form,
            text="Tax Receipt Received",
            variable=fields['tax_receipt'],
            font=('Georgia', 11),
            bg=self.colors['bg'],
            fg=self.colors['text_light'],
            selectcolor=self.colors['content_bg']
        ).pack(anchor='w', pady=(10, 10))
        
        def save():
            try:
                amount = float(fields['amount'].get())
            except ValueError:
                messagebox.showwarning("Invalid Amount", "Please enter a valid number for amount")
                return
            
            charity = {
                'id': len(self.charities) + 1,
                'organization': fields['organization'].get(),
                'amount': amount,
                'date': fields['date'].get(),
                'purpose': fields['purpose'].get(),
                'tax_receipt': fields['tax_receipt'].get()
            }
            
            if not charity['organization']:
                messagebox.showwarning("Missing Info", "Please enter organization name")
                return
            
            self.charities.append(charity)
            
            # Save to file
            operations_dir = self.base_dir / "operations"
            operations_dir.mkdir(exist_ok=True)
            with open(operations_dir / "charities.json", 'w') as f:
                json.dump(self.charities, f, indent=2)
            
            dialog.destroy()
            self.show_operations()
        
        # Buttons
        button_frame = tk.Frame(dialog, bg=self.colors['bg'])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="✓ Save",
            font=('Georgia', 12, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            padx=30,
            pady=10,
            cursor='hand2',
            command=save
        ).pack(side='left', padx=10)
        
        tk.Button(
            button_frame,
            text="Cancel",
            font=('Georgia', 12),
            bg=self.colors['navy'],
            fg=self.colors['text_light'],
            padx=30,
            pady=10,
            cursor='hand2',
            command=dialog.destroy
        ).pack(side='left', padx=10)
    
    def delete_charity(self, charity):
        """Delete a charity donation"""
        if messagebox.askyesno("Delete Donation", f"Delete donation to {charity['organization']}?"):
            self.charities.remove(charity)
            operations_dir = self.base_dir / "operations"
            with open(operations_dir / "charities.json", 'w') as f:
                json.dump(self.charities, f, indent=2)
            self.show_operations()
    
    def create_inventory_card(self, parent, item):
        """Create an inventory item card"""
        card = tk.Frame(parent, bg=self.colors['card_bg'], relief='raised', borderwidth=1)
        card.pack(fill='x', padx=10, pady=5)
        
        info_frame = tk.Frame(card, bg=self.colors['card_bg'])
        info_frame.pack(side='left', fill='both', expand=True, padx=15, pady=10)
        
        tk.Label(
            info_frame,
            text=item.get('name', 'N/A'),
            font=('Georgia', 13, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['gold']
        ).pack(anchor='w')
        
        tk.Label(
            info_frame,
            text=f"Quantity: {item.get('quantity', 0)} | Value: ${item.get('value', 0):,.2f}",
            font=('Georgia', 10),
            bg=self.colors['card_bg'],
            fg=self.colors['text_dark']
        ).pack(anchor='w')
        
        button_frame = tk.Frame(card, bg=self.colors['card_bg'])
        button_frame.pack(side='right', padx=15, pady=10)
        
        tk.Button(
            button_frame,
            text="🗑️ Delete",
            font=('Georgia', 9),
            bg='#8B0000',
            fg=self.colors['text_light'],
            padx=10,
            pady=3,
            cursor='hand2',
            command=lambda: self.delete_inventory_item(item)
        ).pack(side='left', padx=2)
    
    def add_inventory_item(self):
        """Add an inventory item"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Inventory Item")
        dialog.geometry("500x700")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(
            dialog,
            text="➕ Add Inventory Item",
            font=('Georgia', 16, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(pady=20)
        
        # Form
        form = tk.Frame(dialog, bg=self.colors['bg'])
        form.pack(fill='both', expand=True, padx=40, pady=20)
        
        fields = {}
        
        # Item Name
        tk.Label(form, text="Item Name:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['name'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['name'].pack(fill='x', pady=(0, 10))
        
        # Quantity
        tk.Label(form, text="Quantity:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['quantity'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['quantity'].pack(fill='x', pady=(0, 10))
        
        # Location
        tk.Label(form, text="Location:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['location'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['location'].pack(fill='x', pady=(0, 10))
        
        # Unit Value
        tk.Label(form, text="Unit Value ($):", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['value'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['value'].pack(fill='x', pady=(0, 10))
        
        # Supplier
        tk.Label(form, text="Supplier:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['supplier'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['supplier'].pack(fill='x', pady=(0, 10))
        
        # Reorder Level
        tk.Label(form, text="Reorder Level:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['reorder_level'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['reorder_level'].pack(fill='x', pady=(0, 10))
        
        def save():
            try:
                quantity = int(fields['quantity'].get())
                value = float(fields['value'].get())
                reorder = int(fields['reorder_level'].get() or 0)
            except ValueError:
                messagebox.showwarning("Invalid Input", "Please enter valid numbers for quantity, value, and reorder level")
                return
            
            item = {
                'id': len(self.inventory) + 1,
                'name': fields['name'].get(),
                'quantity': quantity,
                'location': fields['location'].get(),
                'value': value,
                'supplier': fields['supplier'].get(),
                'reorder_level': reorder
            }
            
            if not item['name']:
                messagebox.showwarning("Missing Info", "Please enter item name")
                return
            
            self.inventory.append(item)
            
            # Save to file
            operations_dir = self.base_dir / "operations"
            operations_dir.mkdir(exist_ok=True)
            with open(operations_dir / "inventory.json", 'w') as f:
                json.dump(self.inventory, f, indent=2)
            
            dialog.destroy()
            self.show_operations()
        
        # Buttons
        button_frame = tk.Frame(dialog, bg=self.colors['bg'])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="✓ Save",
            font=('Georgia', 12, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            padx=30,
            pady=10,
            cursor='hand2',
            command=save
        ).pack(side='left', padx=10)
        
        tk.Button(
            button_frame,
            text="Cancel",
            font=('Georgia', 12),
            bg=self.colors['navy'],
            fg=self.colors['text_light'],
            padx=30,
            pady=10,
            cursor='hand2',
            command=dialog.destroy
        ).pack(side='left', padx=10)
    
    def delete_inventory_item(self, item):
        """Delete an inventory item"""
        if messagebox.askyesno("Delete Item", f"Delete {item['name']}?"):
            self.inventory.remove(item)
            operations_dir = self.base_dir / "operations"
            with open(operations_dir / "inventory.json", 'w') as f:
                json.dump(self.inventory, f, indent=2)
            self.show_operations()
    
    def create_asset_card(self, parent, asset):
        """Create an asset card"""
        card = tk.Frame(parent, bg=self.colors['card_bg'], relief='raised', borderwidth=1)
        card.pack(fill='x', padx=10, pady=5)
        
        info_frame = tk.Frame(card, bg=self.colors['card_bg'])
        info_frame.pack(side='left', fill='both', expand=True, padx=15, pady=10)
        
        tk.Label(
            info_frame,
            text=asset.get('name', 'N/A'),
            font=('Georgia', 13, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['gold']
        ).pack(anchor='w')
        
        tk.Label(
            info_frame,
            text=f"Type: {asset.get('type', 'N/A')} | Value: ${asset.get('value', 0):,.2f}",
            font=('Georgia', 10),
            bg=self.colors['card_bg'],
            fg=self.colors['text_dark']
        ).pack(anchor='w')
        
        button_frame = tk.Frame(card, bg=self.colors['card_bg'])
        button_frame.pack(side='right', padx=15, pady=10)
        
        tk.Button(
            button_frame,
            text="🗑️ Delete",
            font=('Georgia', 9),
            bg='#8B0000',
            fg=self.colors['text_light'],
            padx=10,
            pady=3,
            cursor='hand2',
            command=lambda: self.delete_asset(asset)
        ).pack(side='left', padx=2)
    
    def add_asset(self):
        """Add an asset"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Asset")
        dialog.geometry("500x700")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(
            dialog,
            text="➕ Add Asset",
            font=('Georgia', 16, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        ).pack(pady=20)
        
        # Form
        form = tk.Frame(dialog, bg=self.colors['bg'])
        form.pack(fill='both', expand=True, padx=40, pady=20)
        
        fields = {}
        
        # Asset Name
        tk.Label(form, text="Asset Name:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['name'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['name'].pack(fill='x', pady=(0, 10))
        
        # Type
        tk.Label(form, text="Type:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['type'] = ttk.Combobox(form, font=('Georgia', 11), values=['Vehicle', 'Equipment', 'Property', 'Technology', 'Furniture', 'Other'])
        fields['type'].pack(fill='x', pady=(0, 10))
        
        # Purchase Date
        tk.Label(form, text="Purchase Date:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['purchase_date'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['purchase_date'].pack(fill='x', pady=(0, 10))
        fields['purchase_date'].insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Value
        tk.Label(form, text="Value ($):", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['value'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['value'].pack(fill='x', pady=(0, 10))
        
        # Location
        tk.Label(form, text="Location:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['location'] = tk.Entry(form, font=('Georgia', 11), bg=self.colors['content_bg'], fg=self.colors['text_light'])
        fields['location'].pack(fill='x', pady=(0, 10))
        
        # Maintenance Notes
        tk.Label(form, text="Maintenance Notes:", font=('Georgia', 11), bg=self.colors['bg'], fg=self.colors['text_light']).pack(anchor='w', pady=(10, 5))
        fields['maintenance'] = tk.Text(form, font=('Georgia', 10), bg=self.colors['content_bg'], fg=self.colors['text_light'], height=4)
        fields['maintenance'].pack(fill='x', pady=(0, 10))
        
        def save():
            try:
                value = float(fields['value'].get())
            except ValueError:
                messagebox.showwarning("Invalid Value", "Please enter a valid number for value")
                return
            
            asset = {
                'id': len(self.assets) + 1,
                'name': fields['name'].get(),
                'type': fields['type'].get(),
                'purchase_date': fields['purchase_date'].get(),
                'value': value,
                'location': fields['location'].get(),
                'maintenance': fields['maintenance'].get('1.0', 'end-1c')
            }
            
            if not asset['name']:
                messagebox.showwarning("Missing Info", "Please enter asset name")
                return
            
            self.assets.append(asset)
            
            # Save to file
            operations_dir = self.base_dir / "operations"
            operations_dir.mkdir(exist_ok=True)
            with open(operations_dir / "assets.json", 'w') as f:
                json.dump(self.assets, f, indent=2)
            
            dialog.destroy()
            self.show_operations()
        
        # Buttons
        button_frame = tk.Frame(dialog, bg=self.colors['bg'])
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="✓ Save",
            font=('Georgia', 12, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            padx=30,
            pady=10,
            cursor='hand2',
            command=save
        ).pack(side='left', padx=10)
        
        tk.Button(
            button_frame,
            text="Cancel",
            font=('Georgia', 12),
            bg=self.colors['navy'],
            fg=self.colors['text_light'],
            padx=30,
            pady=10,
            cursor='hand2',
            command=dialog.destroy
        ).pack(side='left', padx=10)
    
    def delete_asset(self, asset):
        """Delete an asset"""
        if messagebox.askyesno("Delete Asset", f"Delete {asset['name']}?"):
            self.assets.remove(asset)
            operations_dir = self.base_dir / "operations"
            with open(operations_dir / "assets.json", 'w') as f:
                json.dump(self.assets, f, indent=2)
            self.show_operations()
    
    # ===== BACKUP/SYNC SYSTEM =====
    
    def on_closing(self):
        """Handle application close - create auto backup"""
        try:
            # Ask if user wants to create backup on exit
            response = messagebox.askyesnocancel(
                "Create Backup?",
                "Would you like to create a backup before closing?\n\n"
                "Yes = Create backup and close\n"
                "No = Close without backup\n"
                "Cancel = Don't close"
            )
            
            if response is None:  # Cancel
                return
            elif response:  # Yes - create backup
                # Create timestamp
                timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                backup_dir = Path("backups")
                backup_dir.mkdir(exist_ok=True)
                backup_path = backup_dir / f"backup_{timestamp}"
                backup_path.mkdir(exist_ok=True)
                
                # Quick backup of essential files
                files_to_backup = [
                    'tasks/tasks.json',
                    'contacts/contacts.json',
                    'financial/transactions.json',
                    'goals/tracked_goals.json',
                    'calendar/meetings.json',
                    'portfolio/tab-names.json'
                ]
                
                # Add weekly financial files
                financial_dir = Path('financial')
                if financial_dir.exists():
                    for week_file in financial_dir.glob('week-*.json'):
                        files_to_backup.append(str(week_file))
                
                # Add portfolio markdown files
                portfolio_dir = Path('portfolio')
                if portfolio_dir.exists():
                    for md_file in portfolio_dir.glob('project-*.md'):
                        files_to_backup.append(str(md_file))
                
                # Copy files
                for file_path in files_to_backup:
                    src = Path(file_path)
                    if src.exists():
                        dest = backup_path / file_path
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(src, dest)
                
                # Create simple manifest
                manifest = {
                    'timestamp': timestamp,
                    'created': datetime.now().isoformat(),
                    'auto_backup': True
                }
                with open(backup_path / 'manifest.json', 'w') as f:
                    json.dump(manifest, f, indent=2)
                
                print(f"✓ Auto-backup created: {backup_path.name}")
            
            # Close application
            self.root.destroy()
            
        except Exception as e:
            print(f"Error during backup: {e}")
            # Close anyway
            self.root.destroy()
    
    def show_backup(self):
        """Display backup and restore management system"""
        self.clear_screen()
        self.current_section = 'backup'
        
        # Title
        title_label = tk.Label(
            self.main_container,
            text="💾 Backup & Restore",
            font=('Georgia', 28, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['gold']
        )
        title_label.pack(pady=20)
        
        # Create backup directory if not exists
        self.backup_dir = Path("backups")
        self.backup_dir.mkdir(exist_ok=True)
        
        # Action buttons frame
        button_frame = tk.Frame(self.main_container, bg=self.colors['bg'])
        button_frame.pack(pady=10)
        
        # Create backup button
        tk.Button(
            button_frame,
            text="📦 Create Backup Now",
            font=('Georgia', 12, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            activebackground=self.colors['gold'],
            activeforeground=self.colors['navy'],
            padx=20,
            pady=10,
            cursor='hand2',
            command=self.create_backup
        ).pack(side='left', padx=10)
        
        # Refresh button
        tk.Button(
            button_frame,
            text="🔄 Refresh",
            font=('Georgia', 12, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['text_light'],
            activebackground=self.colors['navy'],
            activeforeground=self.colors['gold'],
            padx=20,
            pady=10,
            cursor='hand2',
            command=self.show_backup
        ).pack(side='left', padx=10)
        
        # Available backups section
        backups_frame = tk.Frame(self.main_container, bg=self.colors['bg'])
        backups_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        tk.Label(
            backups_frame,
            text="Available Backups",
            font=('Georgia', 18, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        ).pack(pady=10)
        
        # Scrollable list of backups
        list_container = tk.Frame(backups_frame, bg=self.colors['bg'])
        list_container.pack(fill='both', expand=True)
        
        canvas = tk.Canvas(list_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Get all backups sorted by date (newest first)
        backups = self.get_available_backups()
        
        if not backups:
            tk.Label(
                scrollable_frame,
                text="No backups found. Create your first backup!",
                font=('Georgia', 12),
                bg=self.colors['bg'],
                fg=self.colors['text_dark']
            ).pack(pady=50)
        else:
            for backup in backups:
                self.create_backup_card(scrollable_frame, backup)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", on_mousewheel)
    
    def get_available_backups(self):
        """Get list of all available backups with metadata"""
        backups = []
        
        if not self.backup_dir.exists():
            return backups
        
        for backup_path in sorted(self.backup_dir.iterdir(), reverse=True):
            if backup_path.is_dir() and backup_path.name.startswith("backup_"):
                manifest_file = backup_path / "manifest.json"
                
                # Parse timestamp from folder name
                try:
                    timestamp_str = backup_path.name.replace("backup_", "")
                    timestamp = datetime.strptime(timestamp_str, "%Y-%m-%d_%H-%M-%S")
                except:
                    timestamp = datetime.fromtimestamp(backup_path.stat().st_mtime)
                
                # Get backup size
                total_size = sum(f.stat().st_size for f in backup_path.rglob('*') if f.is_file())
                
                # Load manifest if exists
                files_count = 0
                if manifest_file.exists():
                    try:
                        with open(manifest_file, 'r') as f:
                            manifest = json.load(f)
                            files_count = len(manifest.get('files', []))
                    except:
                        pass
                
                backups.append({
                    'path': backup_path,
                    'name': backup_path.name,
                    'timestamp': timestamp,
                    'size': total_size,
                    'files_count': files_count
                })
        
        return backups
    
    def create_backup_card(self, parent, backup):
        """Create a card displaying backup information"""
        card = tk.Frame(
            parent,
            bg=self.colors['card_bg'],
            relief='raised',
            borderwidth=1
        )
        card.pack(fill='x', padx=10, pady=5)
        
        # Info section
        info_frame = tk.Frame(card, bg=self.colors['card_bg'])
        info_frame.pack(side='left', fill='both', expand=True, padx=15, pady=10)
        
        # Timestamp
        tk.Label(
            info_frame,
            text=backup['timestamp'].strftime("%B %d, %Y at %I:%M %p"),
            font=('Georgia', 14, 'bold'),
            bg=self.colors['card_bg'],
            fg=self.colors['gold']
        ).pack(anchor='w')
        
        # Details
        size_mb = backup['size'] / (1024 * 1024)
        details_text = f"{backup['files_count']} files • {size_mb:.2f} MB"
        
        tk.Label(
            info_frame,
            text=details_text,
            font=('Georgia', 10),
            bg=self.colors['card_bg'],
            fg=self.colors['text_dark']
        ).pack(anchor='w')
        
        # Path
        tk.Label(
            info_frame,
            text=backup['name'],
            font=('Georgia', 9),
            bg=self.colors['card_bg'],
            fg=self.colors['text_dark']
        ).pack(anchor='w', pady=(5, 0))
        
        # Action buttons
        button_frame = tk.Frame(card, bg=self.colors['card_bg'])
        button_frame.pack(side='right', padx=15, pady=10)
        
        # Restore button
        tk.Button(
            button_frame,
            text="♻️ Restore",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['gold'],
            fg=self.colors['navy'],
            activebackground=self.colors['gold'],
            activeforeground=self.colors['navy'],
            padx=15,
            pady=5,
            cursor='hand2',
            command=lambda: self.restore_backup(backup['path'])
        ).pack(side='left', padx=5)
        
        # Delete button
        tk.Button(
            button_frame,
            text="🗑️ Delete",
            font=('Georgia', 10, 'bold'),
            bg=self.colors['navy'],
            fg=self.colors['text_dark'],
            activebackground='#8B0000',
            activeforeground=self.colors['text_light'],
            padx=15,
            pady=5,
            cursor='hand2',
            command=lambda: self.delete_backup(backup['path'])
        ).pack(side='left', padx=5)
    
    def create_backup(self):
        """Create a new backup of all application data"""
        try:
            # Create timestamp
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            backup_path = self.backup_dir / f"backup_{timestamp}"
            backup_path.mkdir(exist_ok=True)
            
            # Files to backup
            files_to_backup = [
                'tasks/tasks.json',
                'contacts/contacts.json',
                'financial/transactions.json',
                'goals/tracked_goals.json',
                'calendar/meetings.json',
                'portfolio/tab-names.json'
            ]
            
            # Add all weekly financial files
            financial_dir = Path('financial')
            if financial_dir.exists():
                for week_file in financial_dir.glob('week-*.json'):
                    files_to_backup.append(str(week_file))
            
            # Add all portfolio markdown files
            portfolio_dir = Path('portfolio')
            if portfolio_dir.exists():
                for md_file in portfolio_dir.glob('project-*.md'):
                    files_to_backup.append(str(md_file))
            
            # Add document directory (just metadata, not actual files for now)
            doc_list_file = Path('documents/document_list.json')
            if doc_list_file.exists():
                files_to_backup.append('documents/document_list.json')
            
            # Create manifest
            manifest = {
                'timestamp': timestamp,
                'created': datetime.now().isoformat(),
                'files': []
            }
            
            # Copy each file
            backed_up_count = 0
            for file_path in files_to_backup:
                src = Path(file_path)
                if src.exists():
                    # Create subdirectories in backup
                    dest = backup_path / file_path
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    
                    # Copy file
                    shutil.copy2(src, dest)
                    
                    # Add to manifest
                    manifest['files'].append({
                        'path': file_path,
                        'size': src.stat().st_size,
                        'modified': datetime.fromtimestamp(src.stat().st_mtime).isoformat()
                    })
                    backed_up_count += 1
            
            # Save manifest
            with open(backup_path / 'manifest.json', 'w') as f:
                json.dump(manifest, f, indent=2)
            
            # Cleanup old backups (keep last 10)
            self.cleanup_old_backups(keep_count=10)
            
            messagebox.showinfo(
                "Backup Complete",
                f"✓ Backup created successfully!\n\n"
                f"Files backed up: {backed_up_count}\n"
                f"Location: {backup_path.name}"
            )
            
            # Refresh the backup list
            self.show_backup()
            
        except Exception as e:
            messagebox.showerror("Backup Failed", f"Error creating backup:\n{str(e)}")
    
    def restore_backup(self, backup_path):
        """Restore application data from a backup"""
        # Confirmation dialog
        confirm = messagebox.askyesno(
            "Restore Backup?",
            f"This will restore data from:\n{backup_path.name}\n\n"
            "Current data will be backed up before restoring.\n\n"
            "Do you want to continue?",
            icon='warning'
        )
        
        if not confirm:
            return
        
        try:
            # Create a safety backup of current state
            self.create_backup()
            
            # Load manifest
            manifest_file = backup_path / 'manifest.json'
            if not manifest_file.exists():
                messagebox.showerror("Restore Failed", "Backup manifest not found!")
                return
            
            with open(manifest_file, 'r') as f:
                manifest = json.load(f)
            
            # Restore each file
            restored_count = 0
            for file_info in manifest['files']:
                src = backup_path / file_info['path']
                dest = Path(file_info['path'])
                
                if src.exists():
                    # Create parent directories if needed
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    
                    # Copy file
                    shutil.copy2(src, dest)
                    restored_count += 1
            
            messagebox.showinfo(
                "Restore Complete",
                f"✓ Data restored successfully!\n\n"
                f"Files restored: {restored_count}\n\n"
                "Please restart the application to load the restored data."
            )
            
            # Refresh current view
            self.show_backup()
            
        except Exception as e:
            messagebox.showerror("Restore Failed", f"Error restoring backup:\n{str(e)}")
    
    def delete_backup(self, backup_path):
        """Delete a backup"""
        confirm = messagebox.askyesno(
            "Delete Backup?",
            f"Are you sure you want to delete this backup?\n\n{backup_path.name}\n\n"
            "This action cannot be undone.",
            icon='warning'
        )
        
        if not confirm:
            return
        
        try:
            shutil.rmtree(backup_path)
            messagebox.showinfo("Deleted", "Backup deleted successfully!")
            self.show_backup()
        except Exception as e:
            messagebox.showerror("Delete Failed", f"Error deleting backup:\n{str(e)}")
    
    def cleanup_old_backups(self, keep_count=10):
        """Keep only the most recent N backups"""
        backups = self.get_available_backups()
        
        if len(backups) > keep_count:
            # Delete oldest backups
            for backup in backups[keep_count:]:
                try:
                    shutil.rmtree(backup['path'])
                except:
                    pass
    
    # ===== PRINT SYSTEM =====
    
    def print_current_section(self):
        """Print current section with clean white background and Times New Roman"""
        if self.current_section == 'tasks':
            self.print_tasks()
        elif self.current_section == 'contacts':
            self.print_contacts()
        elif self.current_section == 'financial':
            self.print_financial()
        elif self.current_section == 'goals':
            self.print_goals()
        elif self.current_section == 'calendar':
            self.print_calendar()
        elif self.current_section == 'portfolio':
            self.print_portfolio()
        elif self.current_section == 'corporate':
            self.print_corporate()
        elif self.current_section == 'operations':
            self.print_operations()
        else:
            messagebox.showinfo("Print", "Nothing to print in this section")
    
    def create_print_window(self, title, content):
        """Create a print preview window with clean formatting"""
        print_window = tk.Toplevel(self.root)
        print_window.title(f"Print Preview - {title}")
        print_window.geometry("800x900")
        print_window.configure(bg='white')
        
        # Header with title and date
        header_frame = tk.Frame(print_window, bg='white')
        header_frame.pack(fill='x', padx=40, pady=20)
        
        tk.Label(
            header_frame,
            text=title,
            font=('Times New Roman', 18, 'bold'),
            bg='white',
            fg='black'
        ).pack(anchor='w')
        
        tk.Label(
            header_frame,
            text=f"K.A.R. & Athena Holdings - {datetime.now().strftime('%B %d, %Y')}",
            font=('Times New Roman', 10),
            bg='white',
            fg='#555555'
        ).pack(anchor='w', pady=(5, 0))
        
        # Separator line
        tk.Frame(header_frame, bg='black', height=1).pack(fill='x', pady=10)
        
        # Content area with scrollbar
        content_frame = tk.Frame(print_window, bg='white')
        content_frame.pack(fill='both', expand=True, padx=40, pady=10)
        
        # Scrollable text widget
        text_widget = tk.Text(
            content_frame,
            font=('Times New Roman', 11),
            bg='white',
            fg='black',
            wrap='word',
            relief='flat',
            padx=10,
            pady=10
        )
        
        scrollbar = tk.Scrollbar(content_frame, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side='right', fill='y')
        text_widget.pack(side='left', fill='both', expand=True)
        
        # Insert content
        text_widget.insert('1.0', content)
        text_widget.configure(state='disabled')
        
        # Print button
        button_frame = tk.Frame(print_window, bg='white')
        button_frame.pack(pady=20)
        
        tk.Button(
            button_frame,
            text="🖨️ Send to Printer",
            font=('Times New Roman', 12, 'bold'),
            bg='#4CAF50',
            fg='white',
            padx=30,
            pady=10,
            cursor='hand2',
            command=lambda: self.send_to_printer(text_widget.get('1.0', 'end-1c'), title)
        ).pack(side='left', padx=5)
        
        tk.Button(
            button_frame,
            text="Close",
            font=('Times New Roman', 12),
            bg='#757575',
            fg='white',
            padx=30,
            pady=10,
            cursor='hand2',
            command=print_window.destroy
        ).pack(side='left', padx=5)
    
    def send_to_printer(self, content, title):
        """Send content to default printer"""
        try:
            # Create temporary text file
            temp_file = Path("temp_print.txt")
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(f"{title}\n")
                f.write(f"K.A.R. & Athena Holdings - {datetime.now().strftime('%B %d, %Y')}\n")
                f.write("=" * 80 + "\n\n")
                f.write(content)
            
            # Print using notepad (which respects Times New Roman)
            os.system(f'notepad /p "{temp_file}"')
            
            messagebox.showinfo("Print", "Document sent to printer!")
            
            # Clean up temp file after a delay
            self.root.after(5000, lambda: temp_file.unlink(missing_ok=True))
            
        except Exception as e:
            messagebox.showerror("Print Error", f"Could not print:\n{str(e)}")
    
    def print_tasks(self):
        """Print all tasks"""
        content = ""
        
        # Group by priority
        priorities = {
            'High': [],
            'Medium': [],
            'Low': []
        }
        
        for task in self.tasks:
            priority = task.get('priority', 'Medium')
            priorities[priority].append(task)
        
        for priority in ['High', 'Medium', 'Low']:
            if priorities[priority]:
                content += f"\n{priority.upper()} PRIORITY TASKS\n"
                content += "-" * 50 + "\n\n"
                
                for i, task in enumerate(priorities[priority], 1):
                    status = "✓" if task.get('completed') else "○"
                    content += f"{i}. [{status}] {task['title']}\n"
                    
                    if task.get('due_date'):
                        content += f"   Due: {task['due_date']}\n"
                    
                    if task.get('description'):
                        content += f"   {task['description']}\n"
                    
                    content += "\n"
        
        if not content:
            content = "No tasks to display."
        
        self.create_print_window("Tasks List", content)
    
    def print_contacts(self):
        """Print all contacts"""
        content = ""
        
        for i, contact in enumerate(self.contacts, 1):
            content += f"{i}. {contact['name']}\n"
            
            if contact.get('email'):
                content += f"   Email: {contact['email']}\n"
            
            if contact.get('phone'):
                content += f"   Phone: {contact['phone']}\n"
            
            if contact.get('company'):
                content += f"   Company: {contact['company']}\n"
            
            if contact.get('tags'):
                content += f"   Tags: {', '.join(contact['tags'])}\n"
            
            if contact.get('notes'):
                content += f"   Notes: {contact['notes']}\n"
            
            content += "\n"
        
        if not content:
            content = "No contacts to display."
        
        self.create_print_window("Contacts Directory", content)
    
    def print_financial(self):
        """Print financial summary"""
        content = ""
        
        # Get current week data
        if hasattr(self, 'current_week_data'):
            week_data = self.current_week_data
            
            content += "WEEKLY FINANCIAL SUMMARY\n"
            content += "=" * 50 + "\n\n"
            
            # Revenue
            content += "REVENUE\n"
            content += "-" * 50 + "\n"
            total_revenue = 0
            for item in week_data.get('revenue', []):
                amount = item.get('amount', 0)
                total_revenue += amount
                content += f"  {item.get('description', 'N/A')}: ${amount:,.2f}\n"
            content += f"\nTotal Revenue: ${total_revenue:,.2f}\n\n"
            
            # Expenses
            content += "EXPENSES\n"
            content += "-" * 50 + "\n"
            total_expenses = 0
            for item in week_data.get('expenses', []):
                amount = item.get('amount', 0)
                total_expenses += amount
                content += f"  {item.get('description', 'N/A')}: ${amount:,.2f}\n"
            content += f"\nTotal Expenses: ${total_expenses:,.2f}\n\n"
            
            # Net Profit
            net = total_revenue - total_expenses
            content += "=" * 50 + "\n"
            content += f"NET PROFIT/LOSS: ${net:,.2f}\n"
            content += "=" * 50 + "\n"
        else:
            content = "No financial data loaded."
        
        self.create_print_window("Financial Report", content)
    
    def print_goals(self):
        """Print all goals"""
        goals_file = self.base_dir / "goals" / "tracked_goals.json"
        
        content = ""
        
        if goals_file.exists():
            with open(goals_file, 'r') as f:
                goals = json.load(f)
            
            for i, goal in enumerate(goals, 1):
                content += f"{i}. {goal['name']}\n"
                content += f"   Target: {goal['target']} | Current: {goal['current']}\n"
                
                # Calculate progress percentage
                try:
                    progress = (float(goal['current']) / float(goal['target'])) * 100
                    content += f"   Progress: {progress:.1f}%\n"
                except:
                    content += f"   Progress: N/A\n"
                
                if goal.get('notes'):
                    content += f"   Notes: {goal['notes']}\n"
                
                content += "\n"
        
        if not content:
            content = "No goals to display."
        
        self.create_print_window("Goals Progress", content)
    
    def print_calendar(self):
        """Print all meetings"""
        meetings_file = self.base_dir / "calendar" / "meetings.json"
        
        content = ""
        
        if meetings_file.exists():
            with open(meetings_file, 'r') as f:
                meetings = json.load(f)
            
            # Sort by date
            sorted_meetings = sorted(meetings, key=lambda x: x.get('date', ''))
            
            for i, meeting in enumerate(sorted_meetings, 1):
                content += f"{i}. {meeting['title']}\n"
                content += f"   Date: {meeting.get('date', 'N/A')}\n"
                content += f"   Time: {meeting.get('time', 'N/A')}\n"
                
                if meeting.get('attendees'):
                    content += f"   Attendees: {meeting['attendees']}\n"
                
                if meeting.get('location'):
                    content += f"   Location: {meeting['location']}\n"
                
                if meeting.get('agenda'):
                    content += f"   Agenda: {meeting['agenda']}\n"
                
                content += "\n"
        
        if not content:
            content = "No meetings to display."
        
        self.create_print_window("Calendar & Meetings", content)
    
    def print_portfolio(self):
        """Print portfolio projects"""
        content = ""
        
        # Get all portfolio markdown files
        portfolio_dir = self.base_dir / "portfolio"
        
        if portfolio_dir.exists():
            for md_file in sorted(portfolio_dir.glob('project-*.md')):
                project_num = md_file.stem.replace('project-', '')
                
                # Try to get project name, handle non-numeric filenames
                try:
                    project_name = self.portfolio_names.get(int(project_num), f"Project {project_num}")
                except ValueError:
                    # For non-numeric project names like 'evaluation-criteria'
                    project_name = project_num.replace('-', ' ').title()
                
                content += f"\n{'=' * 80}\n"
                content += f"{project_name.upper()}\n"
                content += f"{'=' * 80}\n\n"
                
                with open(md_file, 'r', encoding='utf-8') as f:
                    project_content = f.read()
                    content += project_content + "\n\n"
        
        if not content:
            content = "No portfolio projects to display."
        
        self.create_print_window("Portfolio Projects", content)
    
    def print_corporate(self):
        """Print corporate document"""
        corporate_file = self.base_dir / "Corporate.md"
        
        if corporate_file.exists():
            with open(corporate_file, 'r', encoding='utf-8') as f:
                content = f.read()
        else:
            content = "No corporate document found."
        
        self.create_print_window("Corporate Document", content)
    
    def print_operations(self):
        """Print operations document"""
        operations_file = self.base_dir / "Operations.md"
        
        if operations_file.exists():
            with open(operations_file, 'r', encoding='utf-8') as f:
                content = f.read()
        else:
            content = "No operations document found."
        
        self.create_print_window("Operations Document", content)
    
def main():
    root = tk.Tk()
    app = BusinessApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
