import { useState } from "react";
import { Box, Typography, TextField, MenuItem, Grid, Paper } from "@mui/material";
import {
  BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, LabelList,
} from "recharts";
import { useQuery } from "@tanstack/react-query";
import axiosInstance from "@/api/axiosInstance";

const NOMBRES_MES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"];
const CYAN = "#38bdf8";
const AZUL_OSCURO = "#0f1729";
const AZUL_PANEL = "#131c33";

function KpiCard({ titulo, valor }: { titulo: string; valor: number | string }) {
  return (
    <Paper
      variant="outlined"
      sx={{
        p: 2.5, textAlign: "center", height: "100%",
        bgcolor: AZUL_PANEL, borderColor: CYAN, borderRadius: 2,
        display: "flex", flexDirection: "column", justifyContent: "center",
      }}
    >
      <Typography variant="body2" sx={{ color: "#cbd5e1" }}>
        {titulo}
      </Typography>
      <Typography variant="h3" sx={{ color: CYAN, fontWeight: 700, mt: 1 }}>
        {valor}
      </Typography>
    </Paper>
  );
}

export default function DashboardHomeView() {
  const now = new Date();
  const [anio, setAnio] = useState(now.getFullYear());
  const [mesDesde, setMesDesde] = useState(1);
  const [mesHasta, setMesHasta] = useState(now.getMonth() + 1);

  const { data } = useQuery({
    queryKey: ["resumen-kpi", anio, mesDesde, mesHasta],
    queryFn: () =>
      axiosInstance
        .get("/dashboard/resumen-kpi", { params: { anio, mes_desde: mesDesde, mes_hasta: mesHasta } })
        .then((r) => r.data),
  });

  const serieMensual = data?.serie_mensual.map((s: any) => ({ ...s, mesLabel: NOMBRES_MES[s.mes - 1] })) ?? [];
  const porPropietario = data?.por_propietario ?? [];

  return (
    <Paper
      sx={{
        bgcolor: AZUL_OSCURO, color: "#fff", p: 16, borderRadius: 2, mb: 4,
        backgroundImage: "radial-gradient(circle at top right, rgba(56,189,248,0.12), transparent 60%)",

        // Rompe el padding lateral del <Container> padre para ir borde a borde
        //width: "100vw",
        //position: "relative",
        //left: "50%",
        //right: "50%",
        //marginLeft: "-50vw",
        //marginRight: "-50vw",



      }}
    >
      <Typography variant="h4" fontWeight={700} mb={4}>
        Panel de gestión de incidentes
      </Typography>

      <Grid container spacing={2} mb={3}>
        <Grid item xs={6} sm={3}>
          <TextField
            fullWidth size="small" type="number" label="Año" value={anio}
            onChange={(e) => setAnio(Number(e.target.value))}
            sx={{ input: { color: "#fff" }, label: { color: "#94a3b8" } }}
          />
        </Grid>
        <Grid item xs={6} sm={3}>
          <TextField
            fullWidth size="small" select label="Desde" value={mesDesde}
            onChange={(e) => setMesDesde(Number(e.target.value))}
            sx={{ input: { color: "#fff" }, label: { color: "#94a3b8" } }}
          >
            {NOMBRES_MES.map((m, i) => <MenuItem key={i + 1} value={i + 1}>{m}</MenuItem>)}
          </TextField>
        </Grid>
        <Grid item xs={6} sm={3}>
          <TextField
            fullWidth size="small" select label="Hasta" value={mesHasta}
            onChange={(e) => setMesHasta(Number(e.target.value))}
            sx={{ input: { color: "#fff" }, label: { color: "#94a3b8" } }}
          >
            {NOMBRES_MES.map((m, i) => <MenuItem key={i + 1} value={i + 1}>{m}</MenuItem>)}
          </TextField>
        </Grid>
      </Grid>

      {data && (
        <Grid container spacing={2}>
          {/* Panel grande: Tickets Cerrados por Propietario */}
          <Grid item xs={12} md={5}>
            <Paper variant="outlined" sx={{ bgcolor: AZUL_PANEL, borderColor: CYAN, borderRadius: 2, p: 2, height: "100%" }}>
              <Typography sx={{ color: "#fff", fontWeight: 600, mb: 1 }}>
                Tickets Cerrados por Propietario
              </Typography>
              {porPropietario.length === 0 ? (
                <Typography variant="body2" sx={{ color: "#94a3b8" }}>Sin datos de propietario en el período.</Typography>
              ) : (
                <Box sx={{ height: Math.max(320, porPropietario.length * 45) }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={porPropietario} layout="vertical" margin={{ left: 10, right: 30 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                      <XAxis type="number" stroke="#94a3b8" allowDecimals={false} />
                      <YAxis type="category" dataKey="propietario" width={110} stroke="#94a3b8" />
                      <Tooltip contentStyle={{ background: AZUL_OSCURO, border: `1px solid ${CYAN}` }} />
                      <Bar dataKey="total_tickets" fill={CYAN} radius={[0, 4, 4, 0]}>
                        <LabelList dataKey="total_tickets" position="right" style={{ fill: CYAN, fontSize: 12 }} />
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </Box>
              )}
            </Paper>
          </Grid>

          {/* 6 tarjetas KPI, en grilla 3x2 */}
          <Grid item xs={12} md={4}>
            <Grid container spacing={2}>
              <Grid item xs={6}><KpiCard titulo="Total Solicitudes a la Fecha" valor={data.total} /></Grid>
              <Grid item xs={6}><KpiCard titulo="Total Prioridad Media" valor={data.total_media} /></Grid>
              <Grid item xs={6}><KpiCard titulo="Total Prioridad Alta" valor={data.total_alta} /></Grid>
              <Grid item xs={6}><KpiCard titulo="Horas Transcurridas" valor={data.total_horas_transcurridas} /></Grid>
              <Grid item xs={6}><KpiCard titulo="Promedio de Horas Soporte" valor={data.promedio_horas_soporte} /></Grid>
              <Grid item xs={6}><KpiCard titulo="Tickets sin Cierre" valor={data.tickets_sin_cierre} /></Grid>
            </Grid>
          </Grid>

          {/* Columna derecha: 2 gráficos de tendencia mensual */}
          <Grid item xs={12} md={3}>
            <Grid container spacing={2} direction="column">
              <Grid item>
                <Paper variant="outlined" sx={{ bgcolor: AZUL_PANEL, borderColor: CYAN, borderRadius: 2, p: 2 }}>
                  <Typography sx={{ color: "#fff", fontWeight: 600, mb: 1, fontSize: 14 }}>
                    Tiempo Promedio de Resolución por Mes
                  </Typography>
                  <Box sx={{ height: 180 }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={serieMensual}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                        <XAxis dataKey="mesLabel" stroke="#94a3b8" fontSize={11} />
                        <YAxis stroke="#94a3b8" allowDecimals={false} fontSize={11} />
                        <Tooltip contentStyle={{ background: AZUL_OSCURO, border: `1px solid ${CYAN}` }} />
                        <Line type="monotone" dataKey="promedio_horas" stroke={CYAN} strokeWidth={3} dot={{ fill: CYAN, r: 3 }} />
                      </LineChart>
                    </ResponsiveContainer>
                  </Box>
                </Paper>
              </Grid>
              <Grid item>
                <Paper variant="outlined" sx={{ bgcolor: AZUL_PANEL, borderColor: CYAN, borderRadius: 2, p: 2 }}>
                  <Typography sx={{ color: "#fff", fontWeight: 600, mb: 1, fontSize: 14 }}>
                    Incidentes Registrados por Mes
                  </Typography>
                  <Box sx={{ height: 180 }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={serieMensual}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                        <XAxis dataKey="mesLabel" stroke="#94a3b8" fontSize={11} />
                        <YAxis stroke="#94a3b8" allowDecimals={false} fontSize={11} />
                        <Tooltip contentStyle={{ background: AZUL_OSCURO, border: `1px solid ${CYAN}` }} />
                        <Bar dataKey="total" fill={CYAN} radius={[3, 3, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </Box>
                </Paper>
              </Grid>
            </Grid>
          </Grid>
        </Grid>
      )}
    </Paper>
  );
}