import { useState } from "react";
import { Outlet, Link as RouterLink, useLocation } from "react-router-dom";
import {
  Box,
  Drawer,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  AppBar,
  Toolbar,
  IconButton,
  Typography,
  Avatar,
  Container,
} from "@mui/material";
import MenuIcon from "@mui/icons-material/Menu";
import CloseIcon from "@mui/icons-material/Close";
import DashboardIcon from "@mui/icons-material/Dashboard";
import PeopleIcon from "@mui/icons-material/People";
import UploadFileIcon from "@mui/icons-material/UploadFile";
import Inventory2Icon from "@mui/icons-material/Inventory2";
import PrintIcon from "@mui/icons-material/Print";
import BarChartIcon from "@mui/icons-material/BarChart";
import CompareArrowsIcon from "@mui/icons-material/CompareArrows";

const DRAWER_WIDTH = 220;
const RUTAS_ANCHO_COMPLETO = ["/dashboard"];

interface NavItem {
  label: string;
  to: string;
  icon: React.ReactNode;
}

const NAV_ITEMS: NavItem[] = [
  { label: "Dashboard", to: "/dashboard", icon: <DashboardIcon fontSize="small" /> },
 // { label: "Maestro Usuarios", to: "/admin/users", icon: <PeopleIcon fontSize="small" /> },
  { label: "Cargar Excel", to: "/admin/upload-excel", icon: <UploadFileIcon fontSize="small" /> },
  { label: "Cargas", to: "/admin/cargas", icon: <Inventory2Icon fontSize="small" /> },
  { label: "Informe de Soporte Mensual", to: "/informe-mensual", icon: <PrintIcon fontSize="small" /> },
  { label: "Comparación de Carga", to: "/carga-por-propietario", icon: <BarChartIcon fontSize="small" /> },
  { label: "Análisis Comparativo", to: "/comparativo", icon: <CompareArrowsIcon fontSize="small" /> },
];

export default function DashboardLayout() {
  // Sin inicio de sesión: se trabaja siempre como Administrador.
  const location = useLocation();
  const [open, setOpen] = useState(true);
  const esAnchoCompleto = RUTAS_ANCHO_COMPLETO.includes(location.pathname);

  return (
    <Box sx={{ display: "flex" }}>
      <Drawer
        variant="persistent"
        open={open}
        sx={{
          width: open ? DRAWER_WIDTH : 0,
          flexShrink: 0,
          "& .MuiDrawer-paper": {
            width: DRAWER_WIDTH,
            boxSizing: "border-box",
            bgcolor: "#0f1729",
            color: "#cbd5e1",
            border: "none",
          },
        }}
      >
        <Box sx={{ px: 2.5, py: 2.5 }}>
          <Typography
            variant="subtitle1"
            sx={{ color: "#38bdf8", fontWeight: 700, letterSpacing: 0.5 }}
          >
            ANÁLISIS DE SOPORTE
          </Typography>
        </Box>

        <List sx={{ px: 1 }}>
          {NAV_ITEMS.map((item) => {
            const activo = location.pathname === item.to;
            return (
              <ListItemButton
                key={item.to}
                component={RouterLink}
                to={item.to}
                sx={{
                  borderRadius: 1,
                  mb: 0.5,
                  color: activo ? "#fff" : "#cbd5e1",
                  bgcolor: activo ? "#0ea5e9" : "transparent",
                  "&:hover": { bgcolor: activo ? "#0ea5e9" : "rgba(255,255,255,0.06)" },
                }}
              >
                <ListItemIcon sx={{ color: "inherit", minWidth: 36 }}>{item.icon}</ListItemIcon>
                <ListItemText
                  primary={item.label}
                  primaryTypographyProps={{ fontSize: 14, fontWeight: activo ? 600 : 400 }}
                />
              </ListItemButton>
            );
          })}
        </List>
      </Drawer>

      <Box
        component="main"
        sx={{
          flexGrow: 1,
          minHeight: "100vh",
          bgcolor: "#f1f5f9",
          ml: open ? 0 : `-${DRAWER_WIDTH}px`,
          transition: "margin 0.2s",
        }}
      >
        <AppBar
          position="static"
          elevation={0}
          sx={{ bgcolor: "#fff", color: "#111", borderBottom: "1px solid #e2e8f0" }}
        >
          <Toolbar sx={{ justifyContent: "space-between" }}>
            <IconButton onClick={() => setOpen((v) => !v)} size="small">
              {open ? <CloseIcon /> : <MenuIcon />}
            </IconButton>

            <Box display="flex" alignItems="center" gap={1.5}>
              <Box textAlign="right">
                <Typography variant="body2" fontWeight={600} lineHeight={1.2}>
                  Administrador Sistema
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  Admin
                </Typography>
              </Box>
              <Avatar sx={{ width: 34, height: 34, bgcolor: "#e2e8f0", color: "#334155" }}>
                A
              </Avatar>
            </Box>
          </Toolbar>
        </AppBar>

        {esAnchoCompleto ? (
          <Box sx={{ mt: 3, mb: 4, px: { xs: 2, sm: 3 } }}>
            <Outlet />
          </Box>
        ) : (
          <Container sx={{ mt: 3, mb: 4 }}>
            <Outlet />
          </Container>
        )}
      </Box>
    </Box>
  );
}






