bl_info = {
    "name": "PadOrbit - Joystick Viewport Control",
    "author": "Your Name",
    "version": (1, 0, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > PadOrbit",
    "description": "Control 3D viewport navigation with any joystick (Windows only)",
    "warning": "Non-commercial use only",
    "doc_url": "https://github.com/yourusername/PadOrbit",
    "tracker_url": "https://github.com/yourusername/PadOrbit/issues",
    "category": "3D View",
}

import bpy
import math
import ctypes
import platform
from mathutils import Vector, Matrix, Euler, Quaternion
from bpy.props import FloatProperty, BoolProperty, IntProperty, EnumProperty
from bpy.types import Operator, Panel, PropertyGroup

# Verifica che siamo su Windows
IS_WINDOWS = platform.system() == "Windows"

# Strutture e costanti Windows per joystick (winmm.dll)
if IS_WINDOWS:
    from ctypes import wintypes
    
    # Costanti
    JOYERR_NOERROR = 0
    JOYCAPS_HASZ = 0x0001
    JOYCAPS_HASR = 0x0002
    JOYCAPS_HASU = 0x0004
    JOYCAPS_HASV = 0x0008
    
    # Struttura JOYCAPS
    class JOYCAPS(ctypes.Structure):
        _fields_ = [
            ("wMid", wintypes.WORD),
            ("wPid", wintypes.WORD),
            ("szPname", wintypes.CHAR * 32),
            ("wXmin", wintypes.UINT),
            ("wXmax", wintypes.UINT),
            ("wYmin", wintypes.UINT),
            ("wYmax", wintypes.UINT),
            ("wZmin", wintypes.UINT),
            ("wZmax", wintypes.UINT),
            ("wNumButtons", wintypes.UINT),
            ("wPeriodMin", wintypes.UINT),
            ("wPeriodMax", wintypes.UINT),
            ("wRmin", wintypes.UINT),
            ("wRmax", wintypes.UINT),
            ("wUmin", wintypes.UINT),
            ("wUmax", wintypes.UINT),
            ("wVmin", wintypes.UINT),
            ("wVmax", wintypes.UINT),
            ("wCaps", wintypes.UINT),
            ("wMaxAxes", wintypes.UINT),
            ("wNumAxes", wintypes.UINT),
            ("wMaxButtons", wintypes.UINT),
            ("szRegKey", wintypes.CHAR * 32),
            ("szOEMVxD", wintypes.CHAR * 260),
        ]
    
    # Struttura JOYINFOEX
    class JOYINFOEX(ctypes.Structure):
        _fields_ = [
            ("dwSize", wintypes.DWORD),
            ("dwFlags", wintypes.DWORD),
            ("dwXpos", wintypes.DWORD),
            ("dwYpos", wintypes.DWORD),
            ("dwZpos", wintypes.DWORD),
            ("dwRpos", wintypes.DWORD),
            ("dwUpos", wintypes.DWORD),
            ("dwVpos", wintypes.DWORD),
            ("dwButtons", wintypes.DWORD),
            ("dwButtonNumber", wintypes.DWORD),
            ("dwPOV", wintypes.DWORD),
            ("dwReserved1", wintypes.DWORD),
            ("dwReserved2", wintypes.DWORD),
        ]
    
    # Carica winmm.dll
    try:
        winmm = ctypes.windll.winmm
    except:
        IS_WINDOWS = False


class JoystickManager:
    """Gestore joystick per Windows usando winmm.dll"""
    
    def __init__(self, joystick_id=0):
        if not IS_WINDOWS:
            raise RuntimeError("Joystick support available only on Windows")
        
        self.joystick_id = joystick_id
        self.caps = JOYCAPS()
        self.info = JOYINFOEX()
        self.info.dwSize = ctypes.sizeof(JOYINFOEX)
        self.info.dwFlags = 0x000000FF  # JOY_RETURNALL
        
        # Carica le capabilities del joystick
        result = winmm.joyGetDevCapsA(joystick_id, ctypes.byref(self.caps), ctypes.sizeof(JOYCAPS))
        if result != JOYERR_NOERROR:
            raise RuntimeError(f"Joystick {joystick_id} not available (error code: {result})")
        
        # Testa se possiamo effettivamente leggere il joystick
        test_result = winmm.joyGetPosEx(joystick_id, ctypes.byref(self.info))
        if test_result != JOYERR_NOERROR:
            raise RuntimeError(f"Joystick {joystick_id} cannot be read (error code: {test_result})")
        
        self.name = self.caps.szPname.decode('ascii', errors='ignore').strip()
        if not self.name:
            self.name = f"Joystick {joystick_id}"
    
    def get_state(self):
        """Ottiene lo stato corrente del joystick"""
        result = winmm.joyGetPosEx(self.joystick_id, ctypes.byref(self.info))
        if result != JOYERR_NOERROR:
            return None
        return self.info
    
    def normalize_axis(self, value, min_val, max_val):
        """Normalizza un valore asse da [min, max] a [-1.0, 1.0]"""
        if max_val == min_val:
            return 0.0
        center = (max_val + min_val) / 2
        range_val = (max_val - min_val) / 2
        return (value - center) / range_val
    
    def get_normalized_axes(self):
        """Ottiene tutti gli assi normalizzati"""
        state = self.get_state()
        if not state:
            return [0, 0, 0, 0, 0, 0]
        
        axes = []
        axes.append(self.normalize_axis(state.dwXpos, self.caps.wXmin, self.caps.wXmax))
        axes.append(self.normalize_axis(state.dwYpos, self.caps.wYmin, self.caps.wYmax))
        axes.append(self.normalize_axis(state.dwZpos, self.caps.wZmin, self.caps.wZmax))
        axes.append(self.normalize_axis(state.dwRpos, self.caps.wRmin, self.caps.wRmax))
        axes.append(self.normalize_axis(state.dwUpos, self.caps.wUmin, self.caps.wUmax))
        axes.append(self.normalize_axis(state.dwVpos, self.caps.wVmin, self.caps.wVmax))
        
        return axes
    
    @staticmethod
    def get_joystick_count():
        """Ritorna il numero di joystick disponibili"""
        if not IS_WINDOWS:
            return 0
        return winmm.joyGetNumDevs()
    
    @staticmethod
    def get_valid_joysticks():
        """Ritorna una lista di ID di joystick effettivamente funzionanti"""
        if not IS_WINDOWS:
            return []
        
        valid = []
        num_devs = winmm.joyGetNumDevs()
        
        for i in range(num_devs):
            try:
                # Testa se il joystick è accessibile
                info = JOYINFOEX()
                info.dwSize = ctypes.sizeof(JOYINFOEX)
                info.dwFlags = 0x000000FF
                
                result = winmm.joyGetPosEx(i, ctypes.byref(info))
                if result == JOYERR_NOERROR:
                    # Ottieni il nome
                    caps = JOYCAPS()
                    if winmm.joyGetDevCapsA(i, ctypes.byref(caps), ctypes.sizeof(JOYCAPS)) == JOYERR_NOERROR:
                        name = caps.szPname.decode('ascii', errors='ignore').strip()
                        if not name:
                            name = f"Joystick {i}"
                        valid.append((i, name))
            except:
                pass
        
        return valid


class PadOrbitProperties(PropertyGroup):
    """Proprietà per l'addon PadOrbit"""
    
    joystick_index: IntProperty(
        name="Joystick Index",
        description="Index of the joystick to use",
        default=0,
        min=0
    )
    
    orbit_speed: FloatProperty(
        name="Orbit Speed",
        description="Speed of camera orbit",
        default=2.0,
        min=0.1,
        max=10.0
    )
    
    zoom_speed: FloatProperty(
        name="Zoom Speed",
        description="Speed of camera zoom",
        default=0.5,
        min=0.1,
        max=5.0
    )
    
    deadzone: FloatProperty(
        name="Deadzone",
        description="Joystick deadzone threshold",
        default=0.15,
        min=0.0,
        max=0.9
    )
    
    invert_x: BoolProperty(
        name="Invert X",
        description="Invert X axis",
        default=False
    )
    
    invert_y: BoolProperty(
        name="Invert Y",
        description="Invert Y axis",
        default=False
    )


class PADORBIT_OT_toggle_control(Operator):
    """Toggle joystick control"""
    bl_idname = "padorbit.toggle_control"
    bl_label = "Toggle Joystick Control"
    bl_options = {'REGISTER'}
    
    _timer = None
    _joystick = None
    _is_running = False
        
    def modal(self, context, event):
        props = context.scene.padorbit_props
        
        if event.type == 'ESC' or not PADORBIT_OT_toggle_control._is_running:
            self.cancel(context)
            return {'CANCELLED'}
        
        if event.type == 'TIMER':
            self.update_camera(context)
        
        return {'PASS_THROUGH'}
    
    def update_camera(self, context):
        """Aggiorna la viewport 3D basandosi sull'input del joystick"""
        if not self._joystick:
            return
        
        props = context.scene.padorbit_props
        
        # Verifica che siamo in una 3D View
        if context.area.type != 'VIEW_3D':
            return
        
        region_3d = context.space_data.region_3d
        if not region_3d:
            return
        
        # Leggi gli assi del joystick
        axes = self._joystick.get_normalized_axes()
        if not axes:
            return
        
        axis_x = axes[0] if len(axes) > 0 else 0
        axis_y = axes[1] if len(axes) > 1 else 0
        axis_zoom = 0
        
        # Zoom con gli assi Z e R (trigger su molti controller)
        if len(axes) > 2:
            axis_zoom = axes[2] if len(axes) > 2 else 0
        
        # Applica deadzone
        if abs(axis_x) < props.deadzone:
            axis_x = 0
        if abs(axis_y) < props.deadzone:
            axis_y = 0
        if abs(axis_zoom) < props.deadzone:
            axis_zoom = 0
        
        # Inverti assi se richiesto
        if props.invert_x:
            axis_x = -axis_x
        if props.invert_y:
            axis_y = -axis_y
        
        # Se non c'è input, non fare nulla
        if axis_x == 0 and axis_y == 0 and axis_zoom == 0:
            return
        
        # Gestione zoom (view_distance)
        if axis_zoom != 0:
            region_3d.view_distance += axis_zoom * props.zoom_speed * 0.5
            region_3d.view_distance = max(0.1, min(1000.0, region_3d.view_distance))
        
        # Rotazione della viewport (come MMB drag in modalità turntable)
        if axis_x != 0 or axis_y != 0:
            delta_x = axis_x * props.orbit_speed * 0.05
            delta_y = axis_y * props.orbit_speed * 0.05
            
            # Salva la distanza dal pivot prima di ruotare
            distance = region_3d.view_distance
            
            # Converti la rotazione corrente in angoli Euler
            current_rotation = region_3d.view_rotation.to_euler('XYZ')
            
            # Modifica gli angoli: 
            # - Z controlla la rotazione orizzontale (azimuth)
            # - X controlla la rotazione verticale (elevation)
            current_rotation.z += delta_x
            current_rotation.x -= delta_y
            
            # Mantieni Y a zero per evitare roll (rotazione laterale)
            current_rotation.y = 0
            
            # Applica la nuova rotazione
            region_3d.view_rotation = current_rotation.to_quaternion()
            region_3d.view_rotation.normalize()
            
            # Mantieni la stessa distanza dal pivot
            # Questo fa sì che ruotiamo ATTORNO al punto, non solo la direzione
            region_3d.view_distance = distance
        
        # Forza aggiornamento della vista
        context.area.tag_redraw()
    
    def execute(self, context):
        if not IS_WINDOWS:
            self.report({'ERROR'}, "Questo addon funziona solo su Windows")
            return {'CANCELLED'}
        
        # Verifica che siamo in una 3D View
        if context.area.type != 'VIEW_3D':
            self.report({'ERROR'}, "Devi essere nella 3D View")
            return {'CANCELLED'}
        
        # Toggle dello stato
        if PADORBIT_OT_toggle_control._is_running:
            PADORBIT_OT_toggle_control._is_running = False
            self.report({'INFO'}, "Joystick control disabilitato")
            return {'FINISHED'}
        
        # Verifica joystick disponibili
        num_joysticks = JoystickManager.get_joystick_count()
        if num_joysticks == 0:
            self.report({'ERROR'}, "Nessun joystick trovato")
            return {'CANCELLED'}
        
        props = context.scene.padorbit_props
        joystick_index = min(props.joystick_index, num_joysticks - 1)
        
        try:
            PADORBIT_OT_toggle_control._joystick = JoystickManager(joystick_index)
        except Exception as e:
            self.report({'ERROR'}, f"Errore inizializzazione joystick: {str(e)}")
            return {'CANCELLED'}
        
        # Imposta il punto focale della vista (pivot point)
        region_3d = context.space_data.region_3d
        if context.selected_objects:
            # Usa il centro degli oggetti selezionati
            locations = [obj.matrix_world.translation for obj in context.selected_objects]
            focus_point = sum(locations, Vector()) / len(locations)
            region_3d.view_location = focus_point
        else:
            # Usa l'origine
            region_3d.view_location = Vector((0, 0, 0))
        
        PADORBIT_OT_toggle_control._is_running = True
        
        # Aggiungi timer
        wm = context.window_manager
        PADORBIT_OT_toggle_control._timer = wm.event_timer_add(0.01, window=context.window)
        context.window_manager.modal_handler_add(self)
        
        joystick_name = PADORBIT_OT_toggle_control._joystick.name
        self.report({'INFO'}, f"Joystick control abilitato: {joystick_name}")
        
        return {'RUNNING_MODAL'}
    
    def cancel(self, context):
        wm = context.window_manager
        if PADORBIT_OT_toggle_control._timer:
            wm.event_timer_remove(PADORBIT_OT_toggle_control._timer)
            PADORBIT_OT_toggle_control._timer = None
        
        PADORBIT_OT_toggle_control._joystick = None
        PADORBIT_OT_toggle_control._is_running = False


class PADORBIT_OT_center_view(Operator):
    """Center view on selection or origin"""
    bl_idname = "padorbit.center_view"
    bl_label = "Center View"
    bl_options = {'REGISTER'}
    
    def execute(self, context):
        if context.area.type != 'VIEW_3D':
            self.report({'ERROR'}, "Devi essere nella 3D View")
            return {'CANCELLED'}
        
        region_3d = context.space_data.region_3d
        
        if context.selected_objects:
            # Centra sugli oggetti selezionati
            locations = [obj.matrix_world.translation for obj in context.selected_objects]
            focus_point = sum(locations, Vector()) / len(locations)
            region_3d.view_location = focus_point
            self.report({'INFO'}, "Vista centrata sulla selezione")
        else:
            # Centra sull'origine
            region_3d.view_location = Vector((0, 0, 0))
            self.report({'INFO'}, "Vista centrata sull'origine")
        
        context.area.tag_redraw()
        return {'FINISHED'}


class PADORBIT_OT_test_joystick(Operator):
    """Test joystick axes and show values"""
    bl_idname = "padorbit.test_joystick"
    bl_label = "Test Joystick"
    bl_options = {'REGISTER'}
    
    def execute(self, context):
        if not IS_WINDOWS:
            self.report({'ERROR'}, "Solo Windows supportato")
            return {'CANCELLED'}
        
        props = context.scene.padorbit_props
        
        try:
            joy = JoystickManager(props.joystick_index)
            axes = joy.get_normalized_axes()
            state = joy.get_state()
            
            # Mostra i valori raw e normalizzati
            msg = f"✓ Joy {props.joystick_index}: {joy.name}"
            print(f"\n{msg}")
            print(f"  Valori RAW:")
            print(f"    X={state.dwXpos} Y={state.dwYpos} Z={state.dwZpos}")
            print(f"    R={state.dwRpos} U={state.dwUpos} V={state.dwVpos}")
            print(f"  Valori NORMALIZZATI:")
            print(f"    X={axes[0]:+.2f} Y={axes[1]:+.2f} Z={axes[2]:+.2f}")
            print(f"    R={axes[3]:+.2f} U={axes[4]:+.2f} V={axes[5]:+.2f}")
            print(f"  Range assi:")
            print(f"    X: {joy.caps.wXmin}-{joy.caps.wXmax}")
            print(f"    Y: {joy.caps.wYmin}-{joy.caps.wYmax}")
            
            # Controlla se c'è movimento
            has_movement = any(abs(ax) > 0.1 for ax in axes[:4])
            if has_movement:
                self.report({'INFO'}, f"✓ {joy.name} - MOVIMENTO RILEVATO!")
            else:
                self.report({'WARNING'}, f"✓ {joy.name} - Connesso ma MUOVI GLI STICK per testare")
            
        except Exception as e:
            self.report({'ERROR'}, f"✗ Joy {props.joystick_index}: {str(e)}")
            return {'CANCELLED'}
        
        return {'FINISHED'}


class PADORBIT_OT_scan_joysticks(Operator):
    """Scan all joysticks and find valid ones"""
    bl_idname = "padorbit.scan_joysticks"
    bl_label = "Scan Joysticks"
    bl_options = {'REGISTER'}
    
    def execute(self, context):
        if not IS_WINDOWS:
            self.report({'ERROR'}, "Solo Windows supportato")
            return {'CANCELLED'}
        
        print("\n=== SCAN JOYSTICK ===")
        valid = JoystickManager.get_valid_joysticks()
        
        if not valid:
            msg = "Nessun joystick valido trovato"
            print(msg)
            self.report({'WARNING'}, msg)
            return {'CANCELLED'}
        
        print(f"Trovati {len(valid)} joystick validi:")
        for idx, name in valid:
            print(f"  [{idx}] {name}")
        
        # Imposta automaticamente il primo joystick valido
        context.scene.padorbit_props.joystick_index = valid[0][0]
        
        self.report({'INFO'}, f"Trovati {len(valid)} joystick - Impostato su [{valid[0][0]}] {valid[0][1]}")
        return {'FINISHED'}


class PADORBIT_PT_main_panel(Panel):
    """Pannello principale di PadOrbit"""
    bl_label = "PadOrbit"
    bl_idname = "PADORBIT_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'PadOrbit'
    
    def draw(self, context):
        layout = self.layout
        props = context.scene.padorbit_props
        
        # Status
        box = layout.box()
        if IS_WINDOWS:
            box.label(text="Windows: Supportato", icon='CHECKMARK')
            
            # Informazioni joystick
            num_joysticks = JoystickManager.get_joystick_count()
            box.label(text=f"Joystick trovati: {num_joysticks}", icon='INFO')
            
            # Scan joystick
            box.operator("padorbit.scan_joysticks", text="Scan Joystick", icon='VIEWZOOM')
            
            # Test joystick specifico
            row = box.row()
            row.prop(props, "joystick_index")
            row.operator("padorbit.test_joystick", text="Test", icon='PLAY')
            
            # Mostra valori joystick in tempo reale se attivo
            if PADORBIT_OT_toggle_control._is_running and PADORBIT_OT_toggle_control._joystick:
                subbox = box.box()
                subbox.label(text="Valori Live:", icon='RADIOBUT_ON')
                try:
                    axes = PADORBIT_OT_toggle_control._joystick.get_normalized_axes()
                    subbox.label(text=f"X: {axes[0]:+.2f}  Y: {axes[1]:+.2f}")
                    subbox.label(text=f"Z: {axes[2]:+.2f}  R: {axes[3]:+.2f}")
                except:
                    pass
        else:
            box.label(text="Sistema: Non supportato", icon='ERROR')
            box.label(text="Solo Windows è supportato", icon='BLANK1')
        
        layout.separator()
        
        # Controlli principali
        box = layout.box()
        box.label(text="Controlli", icon='HAND')
        
        if PADORBIT_OT_toggle_control._is_running:
            box.operator("padorbit.toggle_control", text="Stop Joystick Control", icon='PAUSE')
            
            if PADORBIT_OT_toggle_control._joystick:
                joystick_name = PADORBIT_OT_toggle_control._joystick.name
                box.label(text=f"Attivo: {joystick_name}", icon='RADIOBUT_ON')
        else:
            box.operator("padorbit.toggle_control", text="Start Joystick Control", icon='PLAY')
        
        box.operator("padorbit.center_view", text="Center View", icon='PIVOT_MEDIAN')
        
        layout.separator()
        
        # Impostazioni
        box = layout.box()
        box.label(text="Settings", icon='PREFERENCES')
        
        box.prop(props, "joystick_index")
        box.prop(props, "orbit_speed")
        box.prop(props, "zoom_speed")
        box.prop(props, "deadzone")
        
        layout.separator()
        
        # Opzioni
        box = layout.box()
        box.label(text="Opzioni", icon='SETTINGS')
        
        box.prop(props, "invert_x")
        box.prop(props, "invert_y")


# Classi da registrare
classes = (
    PadOrbitProperties,
    PADORBIT_OT_toggle_control,
    PADORBIT_OT_center_view,
    PADORBIT_OT_test_joystick,
    PADORBIT_OT_scan_joysticks,
    PADORBIT_PT_main_panel,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    
    bpy.types.Scene.padorbit_props = bpy.props.PointerProperty(type=PadOrbitProperties)


def unregister():
    # Stoppa il controllo joystick se attivo
    if PADORBIT_OT_toggle_control._is_running:
        PADORBIT_OT_toggle_control._is_running = False
    
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    
    del bpy.types.Scene.padorbit_props


if __name__ == "__main__":
    register()
