## Colección de usuarios (users)

Esta colección almacenará las credenciales y la información básica de cada desarrollador o miembro del equipo registrado en la plataforma.

**_id**: ObjectId (Identificador único autogenerado por MongoDB).

**username**: String (Nombre de usuario único para identificarse).

**email**: String (Correo electrónico único, validado).

**hashed_password**: String (Contraseña cifrada mediante passlib con algoritmo bcrypt, nunca en texto plano).

**created_at**: Timestamp / Datetime (Fecha y hora de registro en el sistema).