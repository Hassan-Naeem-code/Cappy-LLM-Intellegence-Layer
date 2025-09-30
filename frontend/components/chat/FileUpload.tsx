interface FileUploadProps {
  onFileUpload: (files: FileList) => void
  isUploading: boolean
}

export function FileUpload({ onFileUpload, isUploading }: FileUploadProps) {
  return (
    <div className="mt-2">
      {isUploading && (
        <div className="text-sm text-muted-foreground">
          Uploading files...
        </div>
      )}
    </div>
  )
}