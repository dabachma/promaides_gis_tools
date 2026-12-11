from __future__ import absolute_import

from qgis.PyQt.QtWidgets import QMenu, QMessageBox

from .environment import BASE_DIR
from .version import VERSION
#include here the new function for a connection with the menu
from .dikeline_export import DikelineExport
from .observationpoint_export import ObservationPointExport
from .polygon_export import PolygonExport
from .coastline_export import CoastlineExport
from .densify_linestring import DensifyLinestring
from .river_profile_export import RiverProfileExport
from .dem_export import DEMExport
from .database_export import DatabaseExport
from .hello_world import HelloWorld
from .quick_visualize import QuickVisualize
from .crosssectioncreator import CrossSectionCreator
from .time_viewer import TimeViewer
from .rain_generator import RainGenerator
from .storm_export import StormExport
from .storm_visualize import StormVisualize
from .dam_raster import DAMRasterExport
from .cin_point import CINPointExport
from .cin_connector import CINConnectorExport
from .cin_polygon import CINPolygonExport
from .cin_connector_automatic import CINConnectorExportAuto
from .cin_osm_ci_point_export import OSMCINPointExport
from .sc_osm_point_export import SCOSMPointExport
from .weather_tansfer import WeatherTransfer
from .modules.bc_regular_industry_actors.ui_bc_regular_industry_actors import RegularIndustryActors
from .land_classification import LandClassificationTool
from .evapotranspiration_ptq import EvapotranspirationPTQTool
from .river_temp_export import RiverTempExport
from .navigation_analyzer import Navigation_Analyzer

# NEU: Einbindung deines neuen Hydrologie-Generators
from .promaides_exporter import ProMaIDesExporter

from qgis.PyQt.QtCore import *
from qgis.PyQt.QtGui import *
from qgis.PyQt.QtWidgets import *
import os


class PromaidesToolbox(object):

    def __init__(self, iface):
        self.iface = iface

        #init
        self.plugin_menu = None
        self.submenu_hyd = None
        self.submenu_general = None
        
        # NEU: Variable fuer den neuen Niederschlags-Abfluss Unterpunkt reservieren
        self.submenu_namod = None 

        #HYD
        self.dikeline_exprt = DikelineExport(self.iface)
        self.observationpoint_exprt = ObservationPointExport(self.iface)
        self.polygon_exprt = PolygonExport(self.iface)
        self.coastline_exprt = CoastlineExport(self.iface)
        self.crosssection = CrossSectionCreator(self.iface)
        self.densify = DensifyLinestring(self.iface)
        self.river_profile_exprt = RiverProfileExport(self.iface)
        self.dem_export = DEMExport(self.iface)
        self.time = TimeViewer(self.iface)
        self.weather_transfer = WeatherTransfer(self.iface)
        self.regular_industry_actors = RegularIndustryActors(self.iface)
        self.land_classification = LandClassificationTool(self.iface)
        self.evapotranspiration_ptq = EvapotranspirationPTQTool(self.iface)
        self.river_temp_export = RiverTempExport(self.iface)

        # NEU: Instanziierung deines HBV/HRU Exporters im ProMaIDes-Format
        self.promaides_hydrol_exporter = ProMaIDesExporter(self.iface)

        #HAZ
        self.rain = RainGenerator(self.iface)
        self.storm_export = StormExport(self.iface)
        self.storm_visualize = StormVisualize(self.iface)
        #DAM
        self.dam_raster = DAMRasterExport(self.iface)
        self.navigation_analyzer = Navigation_Analyzer(self.iface)
        #CIN
        self.cin_point = CINPointExport(self.iface)
        self.cin_polygon = CINPolygonExport(self.iface)
        self.cin_connector = CINConnectorExport(self.iface)
        self.cin_connector_automatic = CINConnectorExportAuto(self.iface)
        self.cin_osm_ci_point_import = OSMCINPointExport(self.iface)
        #SC
        self.sc_osm_point_export = SCOSMPointExport(self.iface)
        #General
        self.hello_world = HelloWorld(self.iface)
        self.quick_visualize = QuickVisualize(self.iface)
        self.db_exprt = DatabaseExport(self.iface)

    """
    def tr(self, message):
        return QCoreApplication.translate('PromaidesToolbox', message)
    """
    def initGui(self):
        # 1. Hauptmenue h2_Tools in der Menueleiste verankern
        self.menu = QMenu("h2_Tools", self.iface.mainWindow().menuBar()) 
        actions = self.iface.mainWindow().menuBar().actions()

        # Altes h2_Tools Menue entfernen, falls es noch existiert (Clean Reload)
        residual_menus = [a for a in actions if a.text() == "h2_Tools"]
        for menu in residual_menus:
            self.iface.mainWindow().menuBar().removeAction(menu)
            
        lastAction = actions[-1]                       
        self.iface.mainWindow().menuBar().insertMenu(lastAction, self.menu)

        # 2. Untermenues fuer die beiden Hauptzweige anlegen
        self.submenu_pro = self.menu.addMenu('ProMaIDes')
        self.submenu_lof = self.menu.addMenu('LoFloDes')
        self.submenu_about = self.menu.addAction('About', self.showAbout)

        # 3. Kategoriemenues fuer ProMaIDes erzeugen
        self.submenu_general = self.submenu_pro.addMenu('General')
        self.submenu_haz = self.submenu_pro.addMenu('HAZ')
        self.submenu_hyd = self.submenu_pro.addMenu('HYD')
        
        # HIER IST DEINE NEUE SPALTE:
        self.submenu_namod = self.submenu_pro.addMenu('N-A Mod')
        
        self.submenu_dam = self.submenu_pro.addMenu('DAM')

        # 4. Kategoriemenues fuer LoFloDes erzeugen
        self.submenu_general_lof = self.submenu_lof.addMenu('General')
        self.submenu_haz_lof = self.submenu_lof.addMenu('HAZ')
        self.submenu_hyd_lof = self.submenu_lof.addMenu('HYD')
        self.submenu_dam_lof = self.submenu_lof.addMenu('DAM')

        # =========================================================================
        # AB HIER: KOPPLUNG DER EXPRT-FUNKTIONEN MIT DEN UNTERMENÜS
        # =========================================================================
        
        # NEU: Wir uebergeben das fertige Untermenue direkt an deinen Exporter
        if hasattr(self, 'promaides_hydrol_exporter'):
            self.promaides_hydrol_exporter.initGui(self.submenu_namod)

        # --- Bestehende ProMaIDes Werkzeuge (HYD) ---
        self.observationpoint_exprt.initGui(self.submenu_hyd)
        self.submenu_hyd.addSeparator()
        self.crosssection.initGui(self.submenu_hyd)
        self.densify.initGui(self.submenu_hyd)
        self.river_profile_exprt.initGui(self.submenu_hyd)
        self.submenu_hyd.addSeparator()
        self.dem_export.initGui(self.submenu_hyd)
        self.dikeline_exprt.initGui(self.submenu_hyd)
        self.polygon_exprt.initGui(self.submenu_hyd)
        self.submenu_hyd.addSeparator()
        self.coastline_exprt.initGui(self.submenu_hyd)
        self.submenu_hyd.addSeparator()
        self.time.initGui(self.submenu_hyd)

        # --- ProMaIDes (HAZ) ---
        self.rain.initGui(self.submenu_haz)
        self.storm_export.initGui(self.submenu_haz)
        self.storm_visualize.initGui(self.submenu_haz)

        # --- ProMaIDes (DAM) ---
        self.dam_raster.initGui(self.submenu_dam)
        self.submenu_dam.addSeparator()
        self.cin_point.initGui(self.submenu_dam)
        self.cin_polygon.initGui(self.submenu_dam)
        self.cin_connector.initGui(self.submenu_dam)
        self.cin_connector_automatic.initGui(self.submenu_dam)
        self.cin_osm_ci_point_import.initGui(self.submenu_dam) 
        self.submenu_dam.addSeparator()
        self.sc_osm_point_export.initGui(self.submenu_dam)

        # --- ProMaIDes (General) ---
        self.hello_world.initGui(self.submenu_general)
        self.quick_visualize.initGui(self.submenu_general)
        self.db_exprt.initGui(self.submenu_general)

        # --- LoFloDes Werkzeuge (HYD) ---
        self.observationpoint_exprt.initGui(self.submenu_hyd_lof)
        self.submenu_hyd_lof.addSeparator()
        self.crosssection.initGui(self.submenu_hyd_lof)
        self.densify.initGui(self.submenu_hyd_lof)
        self.river_profile_exprt.initGui(self.submenu_hyd_lof)
        self.river_temp_export.initGui(self.submenu_hyd_lof)
        self.weather_transfer.initGui(self.submenu_hyd_lof)
        self.submenu_hyd_lof.addSeparator()
        self.time.initGui(self.submenu_hyd_lof)
        self.regular_industry_actors.initGui(self.submenu_hyd_lof)
        self.land_classification.initGui(self.submenu_hyd_lof)
        self.evapotranspiration_ptq.initGui(self.submenu_hyd_lof)

        # --- LoFloDes (DAM) ---
        self.navigation_analyzer.initGui(self.submenu_dam_lof)

        # --- LoFloDes (General) ---
        self.hello_world.initGui(self.submenu_general_lof)
        self.quick_visualize.initGui(self.submenu_general_lof)
        self.db_exprt.initGui(self.submenu_general_lof)


    def unload(self):
        # NEU: Sauberes Entladen ueber das uebergebene Menue
        if hasattr(self, 'promaides_hydrol_exporter') and self.submenu_namod:
            self.promaides_hydrol_exporter.unload(self.submenu_namod)

        # Restliche Unload-Kette bleibt unberuehrt
        self.dikeline_exprt.unload(self.submenu_hyd)
        self.observationpoint_exprt.unload(self.submenu_hyd)
        self.polygon_exprt.unload(self.submenu_hyd)
        self.coastline_exprt.unload(self.submenu_hyd)
        self.densify.unload(self.submenu_hyd)
        self.crosssection.unload(self.submenu_hyd)
        self.river_profile_exprt.unload(self.submenu_hyd)
        self.dem_export.unload(self.submenu_hyd)
        self.time.unload(self.submenu_hyd)
        self.rain.unload(self.submenu_haz)
        self.storm_export.unload(self.submenu_haz)
        self.storm_visualize.unload(self.submenu_haz)
        self.dam_raster.unload(self.submenu_dam)
        self.cin_point.unload(self.submenu_dam)
        self.cin_connector.unload(self.submenu_dam)
        self.cin_polygon.unload(self.submenu_dam)
        self.cin_connector_automatic.unload(self.submenu_dam)
        self.cin_osm_ci_point_import.unload(self.submenu_dam)
        self.sc_osm_point_export.unload(self.submenu_dam)
        self.db_exprt.unload(self.submenu_general)
        self.hello_world.unload(self.submenu_general)
        self.quick_visualize.unload(self.submenu_general)
        self.observationpoint_exprt.unload(self.submenu_hyd_lof)
        self.crosssection.unload(self.submenu_hyd_lof)
        self.densify.unload(self.submenu_hyd_lof)
        self.river_profile_exprt.unload(self.submenu_hyd_lof)
        self.river_temp_export.unload(self.submenu_hyd_lof)
        self.time.unload(self.submenu_hyd_lof)
        self.regular_industry_actors.unload(self.submenu_hyd_lof)
        self.land_classification.unload(self.submenu_hyd_lof)
        self.evapotranspiration_ptq.unload(self.submenu_hyd_lof)
        self.navigation_analyzer.unload(self.submenu_hyd_lof)
        self.hello_world.unload(self.submenu_general)
        self.quick_visualize.unload(self.submenu_general)
        self.db_exprt.unload(self.submenu_general)



    def showAbout(self):
        about = open(os.path.join(BASE_DIR, 'ABOUT.html')).read().format(version='.'.join(map(str, VERSION)))
        QMessageBox.about(self.iface.mainWindow(), 'ProMaIDes Toolbox', about)