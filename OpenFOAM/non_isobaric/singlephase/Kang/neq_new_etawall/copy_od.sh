# Copy results to onedrive for cloud storage. Paraview cannot directly read
# the files from a OneDrive folder, so a local copy must be created.

cp -r LF_30/ "$od_dir"/non_isobaric_2023/Kang
cp -r LF_50/ "$od_dir"/non_isobaric_2023/Kang
cp -r LF_80/ "$od_dir"/non_isobaric_2023/Kang
