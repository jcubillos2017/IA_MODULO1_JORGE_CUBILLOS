import { useState } from "react";
import { Grid, Card, CardContent, Typography, TextField, MenuItem, Alert } from "@mui/material";
import { useInformeMensual } from "@/hooks/api/useDashboardData";
import ServerDataTable from "@/components/data/ServerDataTable";
import { useTickets } from "@/hooks/api/useDashboardData";

export default function DashboardView() {
  const now = new Date();
  const [anio, setAnio] = useState(now.getFullYear());
  const [mes, setMes] = useState(now.getMonth() + 1);
  const [prioridad, setPrioridad] = useState("");

  const { data: informe } = useInformeMensual(anio, mes);
  const { data: tickets = [] } = useTickets({ anio, mes, prioridad: prioridad || undefined });

  return (
    <>
      <Grid container spacing={2} mb={3}>
        <Grid item xs={3}>
          <TextField
            fullWidth
            label="Año"
            type="number"
            value={anio}
            onChange={(e) => setAnio(Number(e.target.value))}
          />
        </Grid>
        <Grid item xs={3}>
          <TextField
            fullWidth
            select
            label="Mes"
            value={mes}
            onChange={(e) => setMes(Number(e.target.value))}
          >
            {Array.from({ length: 12 }, (_, i) => i + 1).map((m) => (
              <MenuItem key={m} value={m}>{m}</MenuItem>
            ))}
          </TextField>
        </Grid>
        <Grid item xs={3}>
          <TextField
            fullWidth
            select
            label="Prioridad"
            value={prioridad}
            onChange={(e) => setPrioridad(e.target.value)}
          >
            <MenuItem value="">Todas</MenuItem>
            <MenuItem value="High">High</MenuItem>
            <MenuItem value="Medium">Medium</MenuItem>
          </TextField>
        </Grid>
      </Grid>

      {informe && (
        <Grid container spacing={2} mb={3}>
          <Grid item xs={12} sm={6} md={2.4} display="flex">
            <Card sx={{ flex: 1 }}><CardContent>
              <Typography variant="overline">Total Solicitudes</Typography>
              <Typography variant="h4">{informe.total}</Typography>
              <Typography variant="caption" color="text.secondary">Total Solicitudes Realizadas en el Mes</Typography>
            </CardContent></Card>
          </Grid>
          <Grid item xs={12} sm={6} md={2.4} display="flex">
            <Card sx={{ flex: 1 }}><CardContent>
              <Typography variant="overline">Total Prioridad Media</Typography>
              <Typography variant="h4">{informe.total_media}</Typography>
              <Typography variant="caption" color="text.secondary">{informe.pct_media}% del total</Typography>
            </CardContent></Card>
          </Grid>
          <Grid item xs={12} sm={6} md={2.4} display="flex">
            <Card sx={{ flex: 1 }}><CardContent>
              <Typography variant="overline">Total Prioridad Alta</Typography>
              <Typography variant="h4">{informe.total_alta}</Typography>
              <Typography variant="caption" color="text.secondary">{informe.pct_alta}% del total</Typography>
            </CardContent></Card>
          </Grid>
          <Grid item xs={12} sm={6} md={2.4} display="flex">
            <Card sx={{ flex: 1 }}><CardContent>
              <Typography variant="overline">Horas Transcurridas</Typography>
              <Typography variant="h4">{informe.total_horas_transcurridas}</Typography>
              <Typography variant="caption" color="text.secondary">suma, tickets cerrados</Typography>
            </CardContent></Card>
          </Grid>
          <Grid item xs={12} sm={6} md={2.4} display="flex">
            <Card sx={{ flex: 1 }}><CardContent>
              <Typography variant="overline">Promedio Horas Soporte</Typography>
              <Typography variant="h4">{informe.promedio_horas_soporte}</Typography>
              <Typography variant="caption" color="text.secondary">horas transcurridas / total tickets</Typography>
            </CardContent></Card>
          </Grid>
        </Grid>
      )}

      {informe && informe.tickets_sin_cierre > 0 && (
        <Alert severity="warning" sx={{ mb: 2 }}>
          {informe.tickets_sin_cierre} ticket(s) sin "Hora de cierre" — no se
          incluyen en el cálculo de Horas Transcurridas ni Promedio Horas
          Soporte. Haz clic en el ícono ⚠ en la columna "Hora de cierre" de
          la tabla para corregirlos.
        </Alert>
      )}

      <ServerDataTable rows={tickets} />
    </>
  );
}
