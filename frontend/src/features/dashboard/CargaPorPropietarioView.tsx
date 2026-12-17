import { useState } from "react";
import { Box, Typography, TextField, MenuItem, Grid, Card, CardContent, Alert } from "@mui/material";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LabelList } from "recharts";
import { useCargaPorPropietario } from "@/hooks/api/useDashboardData";

export default function CargaPorPropietarioView() {
  const [anio, setAnio] = useState(2026);
  const [mesDesde, setMesDesde] = useState<number | "">(6);

  const { data = [] } = useCargaPorPropietario(anio, mesDesde === "" ? undefined : mesDesde);

  const totalGeneral = data.reduce((acc: number, d: any) => acc + d.total_tickets, 0);

  return (
    <Box>
      <Typography variant="h5" mb={1}>
        Carga de trabajo por Propietario
      </Typography>
      <Typography variant="body2" color="text.secondary" mb={3}>
        Compara la cantidad de tickets cerrados por cada propietario. Antes de
        2026, todos los tickets se cerraban bajo la cuenta genérica
        "Supervisor_TI" (proceso antiguo) — usa el filtro de año/mes para
        excluir ese período si buscas comparar carga real entre técnicos.
      </Typography>

      <Grid container spacing={2} mb={3}>
        <Grid item xs={6} sm={3}>
          <TextField
            fullWidth
            label="Año"
            type="number"
            value={anio}
            onChange={(e) => setAnio(Number(e.target.value))}
          />
        </Grid>
        <Grid item xs={6} sm={3}>
          <TextField
            fullWidth
            select
            label="Desde el mes"
            value={mesDesde}
            onChange={(e) => setMesDesde(e.target.value === "" ? "" : Number(e.target.value))}
          >
            <MenuItem value="">Todo el año</MenuItem>
            {Array.from({ length: 12 }, (_, i) => i + 1).map((m) => (
              <MenuItem key={m} value={m}>{m}</MenuItem>
            ))}
          </TextField>
        </Grid>
      </Grid>

      {data.length === 0 ? (
        <Alert severity="info">
          No hay tickets con propietario registrado en el período seleccionado.
        </Alert>
      ) : (
        <>
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="overline">Total tickets con propietario en el período</Typography>
              <Typography variant="h4">{totalGeneral}</Typography>
            </CardContent>
          </Card>

          <Box sx={{ height: Math.max(300, data.length * 45) }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data} layout="vertical" margin={{ left: 40 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis type="number" allowDecimals={false} />
                <YAxis type="category" dataKey="propietario" width={150} />
                <Tooltip />
                <Bar dataKey="total_tickets" name="Total tickets" fill="#0ea5e9">
                  <LabelList dataKey="total_tickets" position="right" />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Box>
        </>
      )}
    </Box>
  );
}