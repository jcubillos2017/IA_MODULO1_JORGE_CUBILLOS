import { TextField, TextFieldProps } from "@mui/material";
import { UseFormRegisterReturn } from "react-hook-form";

interface FormTextFieldProps extends Omit<TextFieldProps, "error"> {
  registration: UseFormRegisterReturn;
  errorMessage?: string;
}

export default function FormTextField({ registration, errorMessage, ...rest }: FormTextFieldProps) {
  return (
    <TextField
      {...rest}
      {...registration}
      error={!!errorMessage}
      helperText={errorMessage}
      fullWidth
      margin="normal"
    />
  );
}
