import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { FiUploadCloud, FiX, FiFile } from 'react-icons/fi';
import { bytesToMB } from '@/utils/helpers';
import { FILE_UPLOAD_LIMITS } from '@/utils/constants';
import clsx from 'clsx';

interface FileUploadProps {
  onFilesSelected: (files: File[]) => void;
  maxFiles?: number;
  maxSizeMB?: number;
  disabled?: boolean;
}

export default function FileUpload({
  onFilesSelected,
  maxFiles = FILE_UPLOAD_LIMITS.MAX_FILES,
  maxSizeMB = FILE_UPLOAD_LIMITS.MAX_SIZE_MB,
  disabled = false,
}: FileUploadProps) {
  const [files, setFiles] = useState<File[]>([]);
  const [errors, setErrors] = useState<string[]>([]);

  const onDrop = useCallback(
    (acceptedFiles: File[], rejectedFiles: any[]) => {
      setErrors([]);

      // Check file count
      if (files.length + acceptedFiles.length > maxFiles) {
        setErrors([`Maximum ${maxFiles} files allowed`]);
        return;
      }

      // Check file sizes
      const newErrors: string[] = [];
      const validFiles: File[] = [];

      acceptedFiles.forEach((file) => {
        const sizeMB = bytesToMB(file.size);
        if (sizeMB > maxSizeMB) {
          newErrors.push(`${file.name} exceeds ${maxSizeMB}MB limit`);
        } else {
          validFiles.push(file);
        }
      });

      rejectedFiles.forEach((rejection: any) => {
        newErrors.push(`${rejection.file.name} is not a valid file type`);
      });

      if (newErrors.length > 0) {
        setErrors(newErrors);
        return;
      }

      const updatedFiles = [...files, ...validFiles];
      setFiles(updatedFiles);
      onFilesSelected(updatedFiles);
    },
    [files, maxFiles, maxSizeMB, onFilesSelected]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/msword': ['.doc'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
    },
    disabled,
    multiple: true,
  });

  const removeFile = (index: number) => {
    const updatedFiles = files.filter((_, i) => i !== index);
    setFiles(updatedFiles);
    onFilesSelected(updatedFiles);
  };

  return (
    <div className="space-y-4">
      {/* Drop zone */}
      <div
        {...getRootProps()}
        className={clsx(
          'border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-all duration-200',
          isDragActive
            ? 'border-primary-500 bg-primary-50'
            : 'border-gray-300 bg-gray-50 hover:border-primary-400',
          disabled && 'opacity-50 cursor-not-allowed'
        )}
      >
        <input {...getInputProps()} />
        <FiUploadCloud className="w-12 h-12 text-gray-400 mx-auto mb-3" />
        <p className="text-lg font-medium text-gray-900">Drag resumes here</p>
        <p className="text-sm text-gray-600 mt-1">
          or click to browse files (PDF, DOC, DOCX)
        </p>
        <p className="text-xs text-gray-500 mt-2">
          Max file size: {maxSizeMB}MB • Max files: {maxFiles}
        </p>
      </div>

      {/* Errors */}
      {errors.length > 0 && (
        <div className="bg-danger-50 border border-danger-200 rounded-lg p-4">
          <ul className="space-y-1">
            {errors.map((error, idx) => (
              <li key={idx} className="text-sm text-danger-700 flex items-start gap-2">
                <span>•</span>
                {error}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* File list */}
      {files.length > 0 && (
        <div className="space-y-2">
          <p className="text-sm font-medium text-gray-900">
            Selected Files ({files.length})
          </p>
          <div className="space-y-2">
            {files.map((file, idx) => (
              <div
                key={idx}
                className="flex items-center justify-between p-3 bg-white border border-gray-200 rounded-lg"
              >
                <div className="flex items-center gap-3">
                  <FiFile className="w-5 h-5 text-primary-600" />
                  <div>
                    <p className="text-sm font-medium text-gray-900">{file.name}</p>
                    <p className="text-xs text-gray-500">
                      {bytesToMB(file.size).toFixed(2)}MB
                    </p>
                  </div>
                </div>
                <button
                  onClick={() => removeFile(idx)}
                  className="p-1 hover:bg-gray-100 rounded transition-all duration-200"
                >
                  <FiX className="w-5 h-5 text-gray-400" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
