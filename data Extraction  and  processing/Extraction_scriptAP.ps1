# Set the directory containing the audio files
#$directory = "F:\PhD\Tese\Artigos Vieira et al\Vieira et al BioMAP Loule\unsupervised recordings\analise\Benemola 2023 water"
$directory='D:\new\Ilha Mocambique 2022 and selection for Marius\L2_7PausN-Regiao do ponto 40\Logger'
# The directory to store the results
#$base_output_directory = "F:\PhD\Tese\Artigos Vieira et al\Vieira et al BioMAP Loule\unsupervised recordings\analise\Benemola 2023 water indicesOutput2"
$base_output_directory = "D:\new\Ilha Mocambique 2022 and selection for Marius\L2_7PausN-Regiao do ponto 40\Logger indicesOutput01"
#Get the Timestamp
$TimeStamp = "+00"
 
#Get all text files from a Folder and rename them by appending Timestamp
#Get-ChildItem "$directory\*" -Include "*.mp3", "*.wav" | ForEach-Object { 
#    Rename-Item -Path $_.FullName -NewName #"$($_.DirectoryName)\$($_.BaseName)$TimeStamp$($_.Extension)"
#}

# Get a list of audio files inside the directory
# (Get-ChildItem is just like ls, or dir)
$files = Get-ChildItem "$directory\*" -Include "*.mp3", "*.wav"


# iterate through each file
foreach($file in $files) {
    Write-Output ("Processing " + $file.FullName)

    # get just the name of the file
    $file_name = $file.Name

    # make a folder for results
    $output_directory = "$base_output_directory\$file_name"
    mkdir $output_directory

    # prepare command
    #$command = "C:\Users\manue\AP\AnalysisPrograms.exe audio2csv `"$file`" `"Towsey.Acoustic.yml`" `"$output_directory`" -n"
    $command ="C:\Users\DELL\AP\AnalysisPrograms.exe audio2csv `"$file`" `"Towsey.Acoustic.yml`" `"$output_directory`" -n"
    # finally, execute the command
    Invoke-Expression $command
}