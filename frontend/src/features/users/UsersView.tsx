import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Table, TableBody, TableCell, TableHead, TableRow, Chip, Button } from "@mui/material";
import axiosInstance from "@/api/axiosInstance";

interface UserOut {
  id: number;
  email: string;
  role: "admin" | "gerencia";
  activo: boolean;
}

export default function UsersView() {
  const queryClient = useQueryClient();

  const { data: usuarios = [] } = useQuery<UserOut[]>({
    queryKey: ["users"],
    queryFn: () => axiosInstance.get("/users").then((r) => r.data),
  });

  const desactivar = useMutation({
    mutationFn: (userId: number) => axiosInstance.patch(`/users/${userId}/desactivar`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["users"] }),
  });

  return (
    <Table>
      <TableHead>
        <TableRow>
          <TableCell>Email</TableCell>
          <TableCell>Rol</TableCell>
          <TableCell>Estado</TableCell>
          <TableCell>Acciones</TableCell>
        </TableRow>
      </TableHead>
      <TableBody>
        {usuarios.map((u) => (
          <TableRow key={u.id}>
            <TableCell>{u.email}</TableCell>
            <TableCell>{u.role}</TableCell>
            <TableCell>
              <Chip label={u.activo ? "Activo" : "Inactivo"} color={u.activo ? "success" : "default"} size="small" />
            </TableCell>
            <TableCell>
              {u.activo && (
                <Button size="small" color="error" onClick={() => desactivar.mutate(u.id)}>
                  Desactivar
                </Button>
              )}
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
