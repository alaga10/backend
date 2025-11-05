<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST');
header('Access-Control-Allow-Headers: Content-Type');

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    echo json_encode(['error' => 'Only POST method allowed']);
    exit;
}

if (!isset($_FILES['image']) || $_FILES['image']['error'] !== UPLOAD_ERR_OK) {
    echo json_encode(['error' => 'No image uploaded or upload error']);
    exit;
}

$uploadDir = 'uploads/';
if (!is_dir($uploadDir)) {
    mkdir($uploadDir, 0777, true);
}

$file = $_FILES['image'];
$fileName = time() . '_' . uniqid() . '_' . basename($file['name']);
$uploadPath = $uploadDir . $fileName;

if (move_uploaded_file($file['tmp_name'], $uploadPath)) {
    
    $fullImagePath = __DIR__ . '/' . $uploadPath;
    $pythonScript = __DIR__ . '/predict.py';
    
    // Make sure the paths exist
    if (!file_exists($pythonScript)) {
        echo json_encode(['error' => 'Python script not found']);
        exit;
    }
    
    if (!file_exists($fullImagePath)) {
        echo json_encode(['error' => 'Uploaded image not found']);
        exit;
    }
    
    // Try different Python commands
    $pythonCommands = ['python', 'python3', 'py'];
    $output = null;
    $executed = false;
    
    foreach ($pythonCommands as $pythonCmd) {
        $command = escapeshellcmd($pythonCmd) . ' ' . escapeshellarg($pythonScript) . ' ' . escapeshellarg($fullImagePath) . ' 2>&1';
        
        // Execute the command
        $output = shell_exec($command);
        
        if ($output && !empty(trim($output))) {
            $executed = true;
            break;
        }
    }
    
    if (!$executed || empty($output)) {
        echo json_encode([
            'error' => 'Failed to execute Python script',
            'debug' => [
                'python_script' => $pythonScript,
                'image_path' => $fullImagePath,
                'last_command' => isset($command) ? $command : 'No command executed',
                'output' => $output
            ]
        ]);
        exit;
    }
    
    // Log the raw output for debugging
    error_log("Python script output: " . $output);
    
    if ($output) {
        // Split output into lines
        $lines = explode("\n", trim($output));
        $jsonResult = null;
        
        // Look for JSON result (should be the last non-empty line)
        for ($i = count($lines) - 1; $i >= 0; $i--) {
            $trimmedLine = trim($lines[$i]);
            if (!empty($trimmedLine) && (substr($trimmedLine, 0, 1) === '{')) {
                $jsonResult = $trimmedLine;
                break;
            }
        }
        
        if ($jsonResult) {
            $result = json_decode($jsonResult, true);
            
            if ($result && isset($result['prediction'])) {
                // Success - return the prediction with image URL
                echo json_encode([
                    'prediction' => $result['prediction'],
                    'confidence' => $result['confidence'],
                    'symptoms' => isset($result['symptoms']) ? $result['symptoms'] : [],
                    'recommended_actions' => isset($result['recommended_actions']) ? $result['recommended_actions'] : [],
                    'image_url' => 'http://172.25.15.242/backend/' . $uploadPath
                ]);
            } else {
                // JSON decoded but missing prediction
                echo json_encode([
                    'error' => 'Invalid prediction result format',
                    'debug' => [
                        'json_result' => $jsonResult,
                        'decoded_result' => $result,
                        'full_output' => $output
                    ]
                ]);
            }
        } else {
            // No valid JSON found
            echo json_encode([
                'error' => 'No valid JSON result found in Python output',
                'debug' => [
                    'full_output' => $output,
                    'lines' => $lines
                ]
            ]);
        }
    } else {
        echo json_encode([
            'error' => 'No output from Python script',
            'debug' => [
                'command' => isset($command) ? $command : 'No command',
                'python_script' => $pythonScript,
                'image_path' => $fullImagePath
            ]
        ]);
    }
    
} else {
    echo json_encode(['error' => 'Failed to save uploaded image']);
}
?>