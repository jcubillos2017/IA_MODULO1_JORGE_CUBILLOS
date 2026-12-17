import { useState } from "react";
import {
  Box, Typography, TextField, MenuItem, Grid, Card, CardContent, Alert, Paper,
  Table, TableHead, TableBody, TableRow, TableCell,
} from "@mui/material";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, LabelList,
} from "recharts";
import { useComparativoMensual } from "@/hooks/api/useDashboardData";

const NOMBRES_MES = [
  "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
  "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
];

export default function ComparativoView() {
  const [anioActual, setAnioActual] = useState(2026);
  const [anioAnterior, setAnioAnterior] = useState(2025);
  const [mesHasta, setMesHasta] = useState(6);

  const { data, isLoading } = useComparativoMensual(anioActual, anioAnterior, mesHasta);

  const datosVolumen = data?.meses.map((mes: number, i: number) => ({
    mes: NOMBRES_MES[mes - 1],
    [anioAnterior]: data.serie_anterior[i].total,
    [anioActual]: data.serie_actual[i].total,
  })) ?? [];

  const datosPrioridad = data?.meses.map((mes: number, i: number) => ({
    mes: NOMBRES_MES[mes - 1],
    [`Alta ${anioAnterior}`]: data.serie_anterior[i].total_alta,
    [`Alta ${anioActual}`]: data.serie_actual[i].total_alta,
  })) ?? [];

  return (
    <Box>
      <Typography variant="h5" mb={1}>
        Análisis Comparativo
      </Typography>
      <Typography variant="body2" color="text.secondary" mb={3}>
        Comparativa {NOMBRES_MES[0]}–{NOMBRES_MES[mesHasta - 1]}, {anioAnterior} vs {anioActual}.
      </Typography>

      <Grid container spacing={2} mb={3}>
        <Grid item xs={6} sm={3}>
          <TextField
            fullWidth label="Año anterior" type="number"
            value={anioAnterior} onChange={(e) => setAnioAnterior(Number(e.target.value))}
          />
        </Grid>
        <Grid item xs={6} sm={3}>
          <TextField
            fullWidth label="Año actual" type="number"
            value={anioActual} onChange={(e) => setAnioActual(Number(e.target.value))}
          />
        </Grid>
        <Grid item xs={6} sm={3}>
          <TextField
            fullWidth select label="Comparar hasta el mes"
            value={mesHasta} onChange={(e) => setMesHasta(Number(e.target.value))}
          >
            {NOMBRES_MES.map((nombre, i) => (
              <MenuItem key={i + 1} value={i + 1}>{nombre}</MenuItem>
            ))}
          </TextField>
        </Grid>
      </Grid>

      {isLoading && <Typography>Cargando...</Typography>}

      {data && (
        <>
          {/* Resumen ejecutivo */}
          <Grid container spacing={2} mb={3}>
            <Grid item xs={12} sm={6} md={3}>
              <Card><CardContent>
                <Typography variant="overline">Solicitudes totales</Typography>
                <Typography variant="h5">
                  {data.resumen.total_anterior} → {data.resumen.total_actual}
                </Typography>
                <Typography variant="caption" color={data.resumen.variacion_pct >= 0 ? "error" : "success.main"}>
                  {data.resumen.variacion_pct >= 0 ? "+" : ""}{data.resumen.variacion_pct}%
                </Typography>
              </CardContent></Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card><CardContent>
                <Typography variant="overline">Prioridad Alta</Typography>
                <Typography variant="h5">
                  {data.resumen.pct_alta_anterior}% → {data.resumen.pct_alta_actual}%
                </Typography>
                <Typography variant="caption" color="text.secondary">% sobre el total</Typography>
              </CardContent></Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card><CardContent>
                <Typography variant="overline">Horas promedio de soporte</Typography>
                <Typography variant="h5">
                  {data.resumen.tiempo_promedio_anterior}h → {data.resumen.tiempo_promedio_actual}h
                </Typography>
              </CardContent></Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card><CardContent>
                <Typography variant="overline">Categoría principal</Typography>
                <Typography variant="body1" fontWeight={600}>
                  {data.resumen.top_categorias[0]?.[0] ?? "—"}
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  {data.resumen.top_categorias[0]?.[1] ?? 0} tickets en {anioActual}
                </Typography>
              </CardContent></Card>
            </Grid>
          </Grid>

          {/* Volumen mensual */}
          <Typography variant="h6" mb={1}>Cantidad de solicitudes</Typography>
          <Box sx={{ height: 340, mb: 1 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={datosVolumen} margin={{ top: 24 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="mes" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Legend />
                <Bar dataKey={anioAnterior} fill="#94a3b8">
                  <LabelList dataKey={anioAnterior} position="top" style={{ fontSize: 12, fill: "#475569" }} />
                </Bar>
                <Bar dataKey={anioActual} fill="#0ea5e9">
                  <LabelList dataKey={anioActual} position="top" style={{ fontSize: 12, fontWeight: 600, fill: "#0369a1" }} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Box>

          <Table size="small" sx={{ mb: 4 }}>
            <TableHead>
              <TableRow>
                <TableCell>Mes</TableCell>
                <TableCell align="right">{anioAnterior}</TableCell>
                <TableCell align="right">{anioActual}</TableCell>
                <TableCell align="right">Variación</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {datosVolumen.map((fila: any) => {
                const anterior = fila[anioAnterior];
                const actual = fila[anioActual];
                const variacion = anterior ? Math.round(((actual - anterior) / anterior) * 100) : actual > 0 ? 100 : 0;
                return (
                  <TableRow key={fila.mes}>
                    <TableCell>{fila.mes}</TableCell>
                    <TableCell align="right">{anterior}</TableCell>
                    <TableCell align="right">{actual}</TableCell>
                    <TableCell align="right" sx={{ color: variacion >= 0 ? "error.main" : "success.main" }}>
                      {variacion >= 0 ? "+" : ""}{variacion}%
                    </TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>

          {/* Prioridad Alta mensual */}
          <Typography variant="h6" mb={1}>Prioridad Alta por mes</Typography>
          <Box sx={{ height: 340, mb: 1 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={datosPrioridad} margin={{ top: 24 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="mes" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Legend />
                <Bar dataKey={`Alta ${anioAnterior}`} fill="#fca5a5">
                  <LabelList dataKey={`Alta ${anioAnterior}`} position="top" style={{ fontSize: 12, fill: "#991b1b" }} />
                </Bar>
                <Bar dataKey={`Alta ${anioActual}`} fill="#dc2626">
                  <LabelList dataKey={`Alta ${anioActual}`} position="top" style={{ fontSize: 12, fontWeight: 600, fill: "#7f1d1d" }} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Box>

          <Table size="small" sx={{ mb: 4 }}>
            <TableHead>
              <TableRow>
                <TableCell>Mes</TableCell>
                <TableCell align="right">Alta {anioAnterior}</TableCell>
                <TableCell align="right">Alta {anioActual}</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {datosPrioridad.map((fila: any) => (
                <TableRow key={fila.mes}>
                  <TableCell>{fila.mes}</TableCell>
                  <TableCell align="right">{fila[`Alta ${anioAnterior}`]}</TableCell>
                  <TableCell align="right">{fila[`Alta ${anioActual}`]}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>

          {/* Conclusiones IA */}
          <Typography variant="h6" mb={1}>Conclusiones e implicancias</Typography>
          <Paper variant="outlined" sx={{ p: 3, whiteSpace: "pre-wrap" }}>
            <Typography variant="body2">{data.conclusiones_ia}</Typography>
          </Paper>
        </>
      )}

      {!isLoading && data && data.resumen.total_actual === 0 && data.resumen.total_anterior === 0 && (
        <Alert severity="info" sx={{ mt: 2 }}>
          No hay tickets cargados para el período seleccionado.
        </Alert>
      )}
    </Box>
  );
}